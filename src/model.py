"""
Modelo de TensorFlow para predecir estadísticas de jugadores
"""
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers # type: ignore
import numpy as np
import os

class NBAStatsPredictor:
    def __init__(self, input_dim=15, output_dim=8):
        """
        input_dim: número de características de entrada
        output_dim: número de estadísticas a predecir (8 categorías)
        """
        self.input_dim = input_dim
        self.output_dim = output_dim
        self.model = None
        self.history = None
    
    def build_model(self, learning_rate=0.001):
        """Construye la arquitectura del modelo"""
        model = keras.Sequential([
            # Input layer
            layers.Input(shape=(self.input_dim,)),
            
            # Hidden layers con Batch Normalization y Dropout
            layers.Dense(256, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.3),
            
            layers.Dense(128, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.3),
            
            layers.Dense(64, activation='relu'),
            layers.BatchNormalization(),
            layers.Dropout(0.2),
            
            layers.Dense(32, activation='relu'),
            layers.BatchNormalization(),
            
            # Output layer (8 categorías)
            layers.Dense(self.output_dim, activation='linear')
        ])
        
        # Compilar modelo
        model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=learning_rate),
            loss='mse',
            metrics=['mae', 'mse']
        )
        
        self.model = model
        print("✓ Modelo construido")
        print(f"  - Parámetros: {model.count_params():,}")
        return model
    
    def train(self, X_train, y_train, X_val=None, y_val=None, 
              epochs=100, batch_size=32, verbose=1):
        """Entrena el modelo"""
        if self.model is None:
            self.build_model()
        
        # Callbacks
        callbacks = [
            keras.callbacks.EarlyStopping(
                monitor='val_loss' if X_val is not None else 'loss',
                patience=15,
                restore_best_weights=True,
                verbose=1
            ),
            keras.callbacks.ReduceLROnPlateau(
                monitor='val_loss' if X_val is not None else 'loss',
                factor=0.5,
                patience=5,
                verbose=1,
                min_lr=1e-7
            )
        ]
        
        # Entrenar
        print(f"\nEntrenando modelo...")
        print(f"  - Épocas: {epochs}")
        print(f"  - Batch size: {batch_size}")
        print(f"  - Samples de entrenamiento: {len(X_train)}")
        
        validation_data = (X_val, y_val) if X_val is not None else None
        
        self.history = self.model.fit(
            X_train, y_train,
            validation_data=validation_data,
            epochs=epochs,
            batch_size=batch_size,
            callbacks=callbacks,
            verbose=verbose
        )
        
        print("✓ Entrenamiento completado")
        return self.history
    
    def predict(self, X):
        """Realiza predicciones"""
        if self.model is None:
            raise ValueError("El modelo no ha sido construido o cargado")
        
        predictions = self.model.predict(X, verbose=0)
        return predictions
    
    def evaluate(self, X_test, y_test):
        """Evalúa el modelo"""
        if self.model is None:
            raise ValueError("El modelo no ha sido construido o cargado")
        
        results = self.model.evaluate(X_test, y_test, verbose=0)
        print(f"\n✓ Evaluación del modelo:")
        print(f"  - Loss: {results[0]:.4f}")
        print(f"  - MAE: {results[1]:.4f}")
        print(f"  - MSE: {results[2]:.4f}")
        
        return results
    
    def save_model(self, filepath='models/nba_predictor.keras'):
        """Guarda el modelo"""
        if self.model is None:
            raise ValueError("No hay modelo para guardar")
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        self.model.save(filepath)
        print(f"✓ Modelo guardado en {filepath}")
    
    def load_model(self, filepath='models/nba_predictor.keras'):
        """Carga un modelo guardado"""
        self.model = keras.models.load_model(filepath)
        print(f"✓ Modelo cargado desde {filepath}")
        return self.model
    
    def get_category_names(self):
        """Retorna los nombres de las categorías predichas"""
        return ['FG%', 'FT%', '3PM', 'PTS', 'REB', 'AST', 'STL', 'BLK']

def create_ensemble_model(input_dim=15, output_dim=8, n_models=3):
    """
    Crea un ensemble de modelos para mejorar predicciones
    """
    models = []
    for i in range(n_models):
        predictor = NBAStatsPredictor(input_dim, output_dim)
        predictor.build_model(learning_rate=0.001 * (0.5 ** i))  # Diferentes learning rates
        models.append(predictor)
    
    print(f"✓ Ensemble creado con {n_models} modelos")
    return models

def predict_with_ensemble(models, X):
    """
    Realiza predicciones usando ensemble (promedio de múltiples modelos)
    """
    predictions = []
    for model in models:
        pred = model.predict(X)
        predictions.append(pred)
    
    # Promedio de predicciones
    ensemble_pred = np.mean(predictions, axis=0)
    return ensemble_pred
