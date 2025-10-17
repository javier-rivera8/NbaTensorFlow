"""
Preprocesamiento de datos para el modelo de TensorFlow
"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
import pickle

class DataPreprocessor:
    def __init__(self):
        self.scaler = StandardScaler()
        self.feature_columns = [
            'games_played', 'minutes_per_game', 'fg_pct', 'ft_pct', 'three_pm', 
            'pts', 'reb', 'ast', 'stl', 'blk', 'tov',
            'fga', 'fgm', 'fta', 'ftm'
        ]
        self.target_columns = [
            'fg_pct', 'ft_pct', 'three_pm', 'pts', 'reb', 'ast', 'stl', 'blk'
        ]
    
    def prepare_data(self, df):
        """Prepara los datos para entrenamiento"""
        # Crear características adicionales
        df = self.create_features(df)
        
        # Separar features y targets
        X = df[self.feature_columns].values
        y = df[self.target_columns].values
        
        # Manejar valores infinitos o NaN
        X = np.nan_to_num(X, nan=0.0, posinf=0.0, neginf=0.0)
        y = np.nan_to_num(y, nan=0.0, posinf=0.0, neginf=0.0)
        
        return X, y
    
    def create_features(self, df):
        """Crea características adicionales"""
        df = df.copy()
        
        # Efficiency features
        df['usage_rate'] = df['fga'] / df['minutes_per_game'] if 'minutes_per_game' in df.columns else 0
        df['true_shooting'] = df['pts'] / (2 * (df['fga'] + 0.44 * df['fta']))
        
        # Per minute stats (ya están en per game, pero útil para normalizar)
        if 'minutes_per_game' in df.columns and df['minutes_per_game'].sum() > 0:
            for col in ['pts', 'reb', 'ast', 'stl', 'blk', 'tov']:
                if col in df.columns:
                    df[f'{col}_per_min'] = df[col] / df['minutes_per_game'].replace(0, 1)
        
        # Manejar divisiones por cero
        df = df.replace([np.inf, -np.inf], 0)
        df = df.fillna(0)
        
        return df
    
    def scale_features(self, X_train, X_test=None):
        """Escala las características"""
        X_train_scaled = self.scaler.fit_transform(X_train)
        
        if X_test is not None:
            X_test_scaled = self.scaler.transform(X_test)
            return X_train_scaled, X_test_scaled
        
        return X_train_scaled
    
    def prepare_time_series_data(self, df, player_id, seasons):
        """
        Prepara datos de series temporales para un jugador
        Usa temporadas anteriores para predecir la siguiente
        """
        player_data = df[df['player_id'] == player_id].sort_values('season')
        
        if len(player_data) < 2:
            return None, None
        
        # Usar todas las temporadas menos la última como features
        X = []
        for i in range(len(player_data) - 1):
            season_data = player_data.iloc[i][self.feature_columns].values
            X.append(season_data)
        
        # La última temporada es el target
        y = player_data.iloc[-1][self.target_columns].values
        
        return np.array(X), y
    
    def split_data(self, X, y, test_size=0.2, random_state=42):
        """Divide los datos en entrenamiento y prueba"""
        return train_test_split(X, y, test_size=test_size, random_state=random_state)
    
    def save_scaler(self, filepath='models/scaler.pkl'):
        """Guarda el scaler entrenado"""
        with open(filepath, 'wb') as f:
            pickle.dump(self.scaler, f)
        print(f"✓ Scaler guardado en {filepath}")
    
    def load_scaler(self, filepath='models/scaler.pkl'):
        """Carga un scaler guardado"""
        with open(filepath, 'rb') as f:
            self.scaler = pickle.load(f)
        print(f"✓ Scaler cargado desde {filepath}")

def prepare_dataset_from_db(db, current_season='2023-24', use_all_seasons_for_ranking=False):
    """Prepara el dataset completo desde la base de datos"""
    # Obtener datos
    data = db.get_all_player_stats()
    df = pd.DataFrame(data)
    
    print(f"✓ Datos obtenidos: {len(df)} registros")
    
    # Separar datos históricos y actuales
    df_historical = df[df['season'] != current_season]
    df_current = df[df['season'] == current_season]
    
    # Si se solicita usar todas las temporadas para ranking
    if use_all_seasons_for_ranking:
        df_all_seasons = df.copy()
        print(f"  - Usando TODAS las temporadas para Z-Scores: {len(df_all_seasons)} registros")
    
    print(f"  - Datos históricos (entrenamiento): {len(df_historical)} registros")
    print(f"  - Temporada actual: {len(df_current)} registros")
    
    preprocessor = DataPreprocessor()
    
    # Preparar datos de entrenamiento (temporadas anteriores)
    if len(df_historical) > 0:
        X_train, y_train = preprocessor.prepare_data(df_historical)
        X_train_scaled = preprocessor.scale_features(X_train)
    else:
        X_train_scaled, y_train = None, None
    
    # Preparar datos actuales para predicción
    if len(df_current) > 0:
        X_current, _ = preprocessor.prepare_data(df_current)
        X_current_scaled = preprocessor.scaler.transform(X_current)
    else:
        X_current_scaled = None
    
    return {
        'X_train': X_train_scaled,
        'y_train': y_train,
        'X_current': X_current_scaled,
        'df_current': df_current,
        'df_all_seasons': df_all_seasons if use_all_seasons_for_ranking else None,
        'preprocessor': preprocessor
    }
