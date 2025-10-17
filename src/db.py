"""
Módulo para manejar conexiones y operaciones con PostgreSQL en Neon
"""
import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()

class Database:
    def __init__(self):
        self.database_url = os.getenv('DATABASE_URL')
        self.conn = None
        
    def connect(self):
        """Establece conexión con la base de datos"""
        try:
            self.conn = psycopg2.connect(self.database_url)
            print("✓ Conexión exitosa a PostgreSQL (Neon)")
            return self.conn
        except Exception as e:
            print(f"✗ Error conectando a la base de datos: {e}")
            raise
    
    def close(self):
        """Cierra la conexión"""
        if self.conn:
            self.conn.close()
            print("✓ Conexión cerrada")
    
    def execute_sql_file(self, filepath):
        """Ejecuta un archivo SQL"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                sql = f.read()
            
            cursor = self.conn.cursor()
            cursor.execute(sql)
            self.conn.commit()
            cursor.close()
            print(f"✓ Ejecutado: {filepath}")
        except Exception as e:
            print(f"✗ Error ejecutando {filepath}: {e}")
            self.conn.rollback()
            raise
    
    def insert_player_stats(self, stats_data):
        """Inserta estadísticas de jugador"""
        query = """
        INSERT INTO player_stats (
            player_id, player_name, season, team, games_played, minutes_per_game,
            fg_pct, ft_pct, three_pm, pts, reb, ast, stl, blk, tov,
            fga, fgm, fta, ftm
        ) VALUES (
            %(player_id)s, %(player_name)s, %(season)s, %(team)s, %(gp)s, %(min)s,
            %(fg_pct)s, %(ft_pct)s, %(fg3m)s, %(pts)s, %(reb)s, %(ast)s, %(stl)s, %(blk)s, %(tov)s,
            %(fga)s, %(fgm)s, %(fta)s, %(ftm)s
        )
        ON CONFLICT (player_id, season) DO UPDATE SET
            team = EXCLUDED.team,
            games_played = EXCLUDED.games_played,
            minutes_per_game = EXCLUDED.minutes_per_game,
            fg_pct = EXCLUDED.fg_pct,
            ft_pct = EXCLUDED.ft_pct,
            three_pm = EXCLUDED.three_pm,
            pts = EXCLUDED.pts,
            reb = EXCLUDED.reb,
            ast = EXCLUDED.ast,
            stl = EXCLUDED.stl,
            blk = EXCLUDED.blk,
            tov = EXCLUDED.tov,
            fga = EXCLUDED.fga,
            fgm = EXCLUDED.fgm,
            fta = EXCLUDED.fta,
            ftm = EXCLUDED.ftm,
            updated_at = CURRENT_TIMESTAMP
        """
        
        try:
            cursor = self.conn.cursor()
            cursor.execute(query, stats_data)
            self.conn.commit()
            cursor.close()
        except Exception as e:
            print(f"✗ Error insertando datos: {e}")
            self.conn.rollback()
            raise
    
    def get_all_player_stats(self, season=None):
        """Obtiene todas las estadísticas de jugadores"""
        query = "SELECT * FROM player_stats"
        if season:
            query += f" WHERE season = '{season}'"
        query += " ORDER BY pts DESC"
        
        cursor = self.conn.cursor(cursor_factory=RealDictCursor)
        cursor.execute(query)
        results = cursor.fetchall()
        cursor.close()
        return results
    
    def save_predictions(self, predictions_data):
        """Guarda predicciones de jugadores"""
        query = """
        INSERT INTO player_predictions (
            player_id, player_name, season,
            predicted_fg_pct, predicted_ft_pct, predicted_three_pm,
            predicted_pts, predicted_reb, predicted_ast, predicted_stl, predicted_blk,
            overall_rank, category_scores, punt_strategy
        ) VALUES (
            %(player_id)s, %(player_name)s, %(season)s,
            %(fg_pct)s, %(ft_pct)s, %(three_pm)s,
            %(pts)s, %(reb)s, %(ast)s, %(stl)s, %(blk)s,
            %(rank)s, %(scores)s, %(strategy)s
        )
        ON CONFLICT (player_id, season) DO UPDATE SET
            predicted_fg_pct = EXCLUDED.predicted_fg_pct,
            predicted_ft_pct = EXCLUDED.predicted_ft_pct,
            predicted_three_pm = EXCLUDED.predicted_three_pm,
            predicted_pts = EXCLUDED.predicted_pts,
            predicted_reb = EXCLUDED.predicted_reb,
            predicted_ast = EXCLUDED.predicted_ast,
            predicted_stl = EXCLUDED.predicted_stl,
            predicted_blk = EXCLUDED.predicted_blk,
            overall_rank = EXCLUDED.overall_rank,
            category_scores = EXCLUDED.category_scores,
            punt_strategy = EXCLUDED.punt_strategy,
            created_at = CURRENT_TIMESTAMP
        """
        
        try:
            cursor = self.conn.cursor()
            cursor.execute(query, predictions_data)
            self.conn.commit()
            cursor.close()
        except Exception as e:
            print(f"✗ Error guardando predicciones: {e}")
            self.conn.rollback()
            raise

    def create_strategy_prediction_tables(self):
        """Crea tablas por estrategia usando el archivo SQL (siempre que exista)."""
        # Las tablas por estrategia ya pueden estar definidas en el SQL principal;
        # aquí sólo intentamos ejecutar de nuevo el archivo si está disponible.
        try:
            self.execute_sql_file('sql/create_player_stats.sql')
            print("✓ Tablas por estrategia creadas/verificadas")
        except Exception as e:
            print(f"✗ Error creando tablas por estrategia: {e}")
            raise

    def save_prediction_to_table(self, predictions_data, table_name='player_predictions'):
        """Inserta una fila de predicción en la tabla especificada."""
        # Construir query dinámico basado en nombres de columnas esperadas
        query = f"""
        INSERT INTO {table_name} (
            player_id, player_name, season,
            predicted_fg_pct, predicted_ft_pct, predicted_three_pm,
            predicted_pts, predicted_reb, predicted_ast, predicted_stl, predicted_blk,
            overall_rank, category_scores, punt_strategy
        ) VALUES (
            %(player_id)s, %(player_name)s, %(season)s,
            %(fg_pct)s, %(ft_pct)s, %(three_pm)s,
            %(pts)s, %(reb)s, %(ast)s, %(stl)s, %(blk)s,
            %(rank)s, %(scores)s, %(strategy)s
        )
        ON CONFLICT (player_id, season) DO UPDATE SET
            predicted_fg_pct = EXCLUDED.predicted_fg_pct,
            predicted_ft_pct = EXCLUDED.predicted_ft_pct,
            predicted_three_pm = EXCLUDED.predicted_three_pm,
            predicted_pts = EXCLUDED.predicted_pts,
            predicted_reb = EXCLUDED.predicted_reb,
            predicted_ast = EXCLUDED.predicted_ast,
            predicted_stl = EXCLUDED.predicted_stl,
            predicted_blk = EXCLUDED.predicted_blk,
            overall_rank = EXCLUDED.overall_rank,
            category_scores = EXCLUDED.category_scores,
            punt_strategy = EXCLUDED.punt_strategy,
            created_at = CURRENT_TIMESTAMP
        """

        try:
            cursor = self.conn.cursor()
            cursor.execute(query, predictions_data)
            self.conn.commit()
            cursor.close()
        except Exception as e:
            print(f"✗ Error guardando predicción en {table_name}: {e}")
            self.conn.rollback()
            raise

def init_database():
    """Inicializa la base de datos con las tablas necesarias"""
    db = Database()
    db.connect()
    db.execute_sql_file('sql/create_player_stats.sql')
    db.close()
    print("✓ Base de datos inicializada")

if __name__ == "__main__":
    init_database()
