"""
Script principal para ejecutar el pipeline completo
"""
import os
import sys
import pandas as pd
import numpy as np

# Agregar src al path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from db import Database
from preprocess import prepare_dataset_from_db
from model import NBAStatsPredictor
from rank import create_draft_rankings

def main():
    """Pipeline principal"""
    print("\n" + "="*80)
    print("NBA FANTASY DRAFT HELPER")
    print("Predicción de Estadísticas y Rankings con TensorFlow")
    print("="*80 + "\n")
    
    # Conectar a base de datos
    print("1. Conectando a PostgreSQL (Neon)...")
    db = Database()
    db.connect()
    
    # Preparar datos
    print("\n2. Preparando datos para entrenamiento...")
    dataset = prepare_dataset_from_db(db, current_season='2023-24', use_all_seasons_for_ranking=True)
    
    if dataset['X_train'] is None or dataset['y_train'] is None:
        print("✗ No hay suficientes datos históricos para entrenar")
        print("  Por favor ejecuta: python src/fetch_data.py")
        db.close()
        return
    
    print(f"✓ Datos preparados:")
    print(f"  - Samples de entrenamiento: {len(dataset['X_train'])}")
    print(f"  - Features: {dataset['X_train'].shape[1]}")
    print(f"  - Targets: {dataset['y_train'].shape[1]}")
    
    # Crear directorios necesarios
    os.makedirs('models', exist_ok=True)
    os.makedirs('data', exist_ok=True)
    
    # Entrenar modelo
    print("\n3. Entrenando modelo de TensorFlow...")
    predictor = NBAStatsPredictor(
        input_dim=dataset['X_train'].shape[1],
        output_dim=8  # 8 categorías fantasy
    )
    
    predictor.build_model(learning_rate=0.001)
    
    # Split para validación
    from sklearn.model_selection import train_test_split
    X_train, X_val, y_train, y_val = train_test_split(
        dataset['X_train'], dataset['y_train'], 
        test_size=0.2, random_state=42
    )
    
    predictor.train(
        X_train, y_train,
        X_val, y_val,
        epochs=100,
        batch_size=32,
        verbose=1
    )
    
    # Evaluar
    print("\n4. Evaluando modelo...")
    predictor.evaluate(X_val, y_val)
    
    # Guardar modelo
    predictor.save_model('models/nba_predictor.keras')
    dataset['preprocessor'].save_scaler('models/scaler.pkl')
    
    # Hacer predicciones para temporada actual
    print("\n5. Generando predicciones para temporada 2023-24...")
    
    if dataset['X_current'] is not None:
        predictions = predictor.predict(dataset['X_current'])
        print(f"✓ Predicciones generadas para {len(predictions)} jugadores")
        
        # Generar rankings USANDO TODAS LAS TEMPORADAS
        print("\n6. Generando rankings de draft (usando todas las temporadas 2021-24)...")
        df_for_ranking = dataset['df_all_seasons'] if dataset['df_all_seasons'] is not None else dataset['df_current']
        df_ranked = create_draft_rankings(
            df_for_ranking, 
            None,  # No usar predicciones, usar datos reales
            db,
            season='2024-25',
            use_real_data=True,
            current_season='2023-24'
        )
        
        print("\n" + "="*80)
        print("✓ PROCESO COMPLETADO EXITOSAMENTE")
        print("="*80)
        print(f"\nResultados guardados:")
        print(f"  - Modelo: models/nba_predictor.keras")
        print(f"  - Scaler: models/scaler.pkl")
        print(f"  - Draft Board: data/draft_board.csv")
        print(f"  - Rankings en base de datos: player_predictions")
        
    else:
        print("✗ No hay datos de la temporada actual para predecir")
        print("  Asegúrate de que fetch_data.py haya obtenido datos de 2023-24")
    
    # Cerrar conexión
    db.close()
    
    print("\n¡Listo para tu draft! 🏀\n")

if __name__ == "__main__":
    main()
