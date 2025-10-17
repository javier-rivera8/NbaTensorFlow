"""
Módulo para obtener datos de jugadores de NBA usando nba_api
"""
from nba_api.stats.endpoints import leaguedashplayerstats
from nba_api.stats.static import players
import pandas as pd
import time
from db import Database

class NBADataFetcher:
    def __init__(self):
        self.db = Database()
        self.categories = ['FG_PCT', 'FT_PCT', 'FG3M', 'PTS', 'REB', 'AST', 'STL', 'BLK']
    
    def get_season_stats(self, season='2023-24', per_mode='PerGame'):
        """
        Obtiene estadísticas de todos los jugadores para una temporada
        season: formato '2023-24'
        per_mode: 'PerGame', 'Totals', 'Per36'
        """
        print(f"Obteniendo datos de la temporada {season}...")
        
        try:
            # Obtener estadísticas de la liga
            stats = leaguedashplayerstats.LeagueDashPlayerStats(
                season=season,
                per_mode_detailed=per_mode,
                measure_type_detailed_defense='Base',
                timeout=60
            )
            
            df = stats.get_data_frames()[0]
            print(f"✓ Obtenidos datos de {len(df)} jugadores")
            
            return df
            
        except Exception as e:
            print(f"✗ Error obteniendo datos: {e}")
            raise
    
    def clean_and_transform(self, df):
        """Limpia y transforma los datos"""
        # Filtrar jugadores con suficientes minutos (al menos 15 minutos por juego)
        df = df[df['MIN'] >= 15].copy()
        
        # Seleccionar columnas relevantes
        columns_map = {
            'PLAYER_ID': 'player_id',
            'PLAYER_NAME': 'player_name',
            'TEAM_ABBREVIATION': 'team',
            'GP': 'gp',
            'MIN': 'min',
            'FG_PCT': 'fg_pct',
            'FT_PCT': 'ft_pct',
            'FG3M': 'fg3m',
            'PTS': 'pts',
            'REB': 'reb',
            'AST': 'ast',
            'STL': 'stl',
            'BLK': 'blk',
            'TOV': 'tov',
            'FGA': 'fga',
            'FGM': 'fgm',
            'FTA': 'fta',
            'FTM': 'ftm'
        }
        
        df_clean = df[columns_map.keys()].rename(columns=columns_map)
        
        # Convertir porcentajes (de 0-1 a 0-100 si es necesario)
        # nba_api ya los da en formato 0-1, los dejamos así
        
        # Manejar valores nulos
        df_clean['fg_pct'] = df_clean['fg_pct'].fillna(0)
        df_clean['ft_pct'] = df_clean['ft_pct'].fillna(0)
        
        print(f"✓ Datos limpios: {len(df_clean)} jugadores elegibles")
        return df_clean
    
    def save_to_database(self, df, season):
        """Guarda los datos en PostgreSQL"""
        print(f"Guardando {len(df)} jugadores en la base de datos...")
        
        self.db.connect()
        
        for idx, row in df.iterrows():
            stats_data = row.to_dict()
            stats_data['season'] = season
            self.db.insert_player_stats(stats_data)
            
            if (idx + 1) % 50 == 0:
                print(f"  Guardados {idx + 1}/{len(df)} jugadores...")
        
        self.db.close()
        print(f"✓ Todos los datos guardados exitosamente")
    
    def fetch_and_save_multiple_seasons(self, seasons=['2021-22', '2022-23', '2023-24']):
        """Obtiene y guarda datos de múltiples temporadas"""
        for season in seasons:
            print(f"\n{'='*60}")
            print(f"Procesando temporada {season}")
            print(f"{'='*60}")
            
            try:
                # Obtener datos
                df = self.get_season_stats(season)
                
                # Limpiar
                df_clean = self.clean_and_transform(df)
                
                # Guardar
                self.save_to_database(df_clean, season)
                
                # Esperar entre requests para no saturar la API
                if season != seasons[-1]:
                    print("Esperando 2 segundos...")
                    time.sleep(2)
                    
            except Exception as e:
                print(f"✗ Error procesando temporada {season}: {e}")
                continue
        
        print(f"\n{'='*60}")
        print("✓ Proceso completado")
        print(f"{'='*60}")

def main():
    """Función principal"""
    fetcher = NBADataFetcher()
    
    # Obtener datos de las últimas 3 temporadas
    # Puedes agregar más temporadas para mejor entrenamiento
    seasons = ['2021-22', '2022-23', '2023-24']
    
    fetcher.fetch_and_save_multiple_seasons(seasons)

if __name__ == "__main__":
    main()
