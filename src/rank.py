"""
Sistema de ranking para draft de fantasy basado en estrategia punt
"""
import pandas as pd
import numpy as np
from scipy import stats
import json

class FantasyRanker:
    def __init__(self):
        self.categories = ['fg_pct', 'ft_pct', 'three_pm', 'pts', 'reb', 'ast', 'stl', 'blk']
        self.category_names = ['FG%', 'FT%', '3PM', 'PTS', 'REB', 'AST', 'STL', 'BLK']
        self.punt_strategies = self._define_punt_strategies()
    
    def _define_punt_strategies(self):
        """Define estrategias de punt comunes"""
        return {
            'balanced': [],  # No punt, balanceado
            'punt_fg': ['fg_pct'],  # Punt FG%
            'punt_ft': ['ft_pct'],  # Punt FT%
            'punt_points': ['pts', 'three_pm'],  # Punt puntos y 3s
            'punt_assists': ['ast'],  # Punt asistencias
            'punt_percentages': ['fg_pct', 'ft_pct'],  # Punt ambos porcentajes
            'punt_big_stats': ['reb', 'blk'],  # Punt estadísticas de grandes
            'punt_guard_stats': ['ast', 'stl', 'three_pm'],  # Punt estadísticas de guards
        }
    
    def calculate_z_scores(self, df, predictions=None):
        """
        Calcula Z-scores para cada categoría
        Z-score = (valor - media) / desviación estándar
        """
        df_scores = df.copy()
        
        # Usar predicciones si están disponibles
        if predictions is not None:
            for i, cat in enumerate(self.categories):
                df_scores[f'pred_{cat}'] = predictions[:, i]
                # Calcular z-score de las predicciones
                df_scores[f'z_{cat}'] = stats.zscore(df_scores[f'pred_{cat}'])
        else:
            # Usar valores actuales
            for cat in self.categories:
                if cat in df.columns:
                    df_scores[f'z_{cat}'] = stats.zscore(df[cat])
        
        return df_scores
    
    def calculate_punt_value(self, df_z, punt_categories=[]):
        """
        Calcula el valor de cada jugador según estrategia punt
        Ignora las categorías punted y suma los z-scores del resto
        """
        df_value = df_z.copy()
        
        # Categorías activas (no punted)
        active_cats = [cat for cat in self.categories if cat not in punt_categories]
        
        # Sumar z-scores de categorías activas
        z_columns = [f'z_{cat}' for cat in active_cats]
        df_value['total_value'] = df_value[z_columns].sum(axis=1)
        
        # Normalizar por número de categorías
        df_value['avg_value'] = df_value['total_value'] / len(active_cats)
        
        return df_value
    
    def calculate_category_scarcity(self, df):
        """
        Calcula la escasez de cada categoría
        Categorías más escasas valen más
        """
        scarcity = {}
        
        for cat in self.categories:
            if cat in df.columns:
                # Coefficient of variation (CV) = std / mean
                # Mayor CV = mayor variabilidad = más escasa
                cv = df[cat].std() / df[cat].mean() if df[cat].mean() != 0 else 0
                scarcity[cat] = cv
        
        return scarcity
    
    def find_best_punt_strategy(self, df_z, player_categories):
        """
        Encuentra la mejor estrategia punt para maximizar el valor del roster
        """
        strategy_scores = {}
        
        for strategy_name, punt_cats in self.punt_strategies.items():
            df_temp = self.calculate_punt_value(df_z, punt_cats)
            avg_score = df_temp['avg_value'].mean()
            strategy_scores[strategy_name] = avg_score
        
        best_strategy = max(strategy_scores, key=strategy_scores.get)
        return best_strategy, strategy_scores
    
    def rank_players(self, df, predictions=None, strategy='balanced', top_n=200, filter_season=None):
        """
        Rankea jugadores según estrategia especificada
        filter_season: Si se especifica, solo muestra jugadores de esa temporada en el ranking final
        """
        # Calcular z-scores usando TODOS los datos disponibles
        df_z = self.calculate_z_scores(df, predictions)
        
        # Si hay que filtrar por temporada, hacerlo DESPUÉS de calcular z-scores
        if filter_season and 'season' in df_z.columns:
            df_z = df_z[df_z['season'] == filter_season].copy()
        
        # Aplicar estrategia punt
        punt_cats = self.punt_strategies.get(strategy, [])
        df_ranked = self.calculate_punt_value(df_z, punt_cats)
        
        # Ordenar por valor
        df_ranked = df_ranked.sort_values('total_value', ascending=False)
        
        # Agregar ranking
        df_ranked['rank'] = range(1, len(df_ranked) + 1)
        
        # Información de categorías
        category_scores = {}
        for cat in self.categories:
            z_col = f'z_{cat}'
            if z_col in df_ranked.columns:
                category_scores[cat] = df_ranked[z_col].tolist()[:top_n]
        
        return df_ranked.head(top_n), category_scores
    
    def compare_strategies(self, df, predictions=None, top_n=100, filter_season=None):
        """
        Compara todas las estrategias punt disponibles
        """
        results = {}
        
        for strategy_name in self.punt_strategies.keys():
            df_ranked, cat_scores = self.rank_players(
                df, predictions, strategy=strategy_name, top_n=top_n, filter_season=filter_season
            )
            
            results[strategy_name] = {
                'top_players': df_ranked[['player_name', 'rank', 'total_value']].head(20).to_dict('records'),
                'avg_value': df_ranked['total_value'].mean(),
                'std_value': df_ranked['total_value'].std()
            }
        
        return results
    
    def generate_draft_board(self, df, predictions=None, strategy='balanced', output_file='draft_board.csv', filter_season=None):
        """
        Genera una tabla de draft recomendada
        """
        df_ranked, cat_scores = self.rank_players(df, predictions, strategy, filter_season=filter_season)
        
        # Seleccionar columnas importantes
        columns = ['rank', 'player_name', 'team', 'total_value', 'avg_value']
        
        # Agregar z-scores de cada categoría
        for cat in self.categories:
            z_col = f'z_{cat}'
            if z_col in df_ranked.columns:
                columns.append(z_col)
        
        draft_board = df_ranked[columns].copy()
        
        # Renombrar columnas para mejor presentación
        rename_map = {f'z_{cat}': f'Z_{name}' 
                     for cat, name in zip(self.categories, self.category_names)}
        draft_board = draft_board.rename(columns=rename_map)
        
        # Guardar
        draft_board.to_csv(output_file, index=False)
        print(f"✓ Draft board guardado en {output_file}")
        
        return draft_board
    
    def print_top_players(self, df_ranked, n=20):
        """Imprime los top N jugadores"""
        print(f"\n{'='*80}")
        print(f"TOP {n} JUGADORES")
        print(f"{'='*80}")
        print(f"{'Rank':<6}{'Jugador':<25}{'Equipo':<8}{'Valor':<10}{'Promedio':<10}")
        print(f"{'-'*80}")
        
        for idx, row in df_ranked.head(n).iterrows():
            print(f"{row['rank']:<6}{row['player_name']:<25}{row.get('team', 'N/A'):<8}"
                  f"{row['total_value']:>8.2f}  {row['avg_value']:>8.2f}")
        
        print(f"{'='*80}\n")

def create_draft_rankings(df, predictions, db, season='2024-25', use_real_data=False, current_season='2023-24'):
    """
    Crea rankings completos y los guarda en la base de datos
    use_real_data: Si es True, usa datos reales en lugar de predicciones
    current_season: Temporada actual para filtrar al final
    """
    ranker = FantasyRanker()
    
    # Si se solicita usar datos reales, ignorar predicciones
    if use_real_data:
        predictions = None
        num_seasons = df['season'].nunique() if 'season' in df.columns else 1
        print(f"\n⚠️  USANDO DATOS REALES DE {num_seasons} TEMPORADAS para calcular Z-Scores")
    
    print("\nAnalizando estrategias punt...")
    
    # Comparar todas las estrategias (filtrar por temporada actual)
    strategy_comparison = ranker.compare_strategies(df, predictions, filter_season=current_season)
    
    print("\n✓ Comparación de estrategias:")
    for strategy, data in strategy_comparison.items():
        print(f"\n  {strategy.upper()}:")
        print(f"    Valor promedio: {data['avg_value']:.3f}")
        print(f"    Top 3 jugadores:")
        for i, player in enumerate(data['top_players'][:3], 1):
            print(f"      {i}. {player['player_name']} (Valor: {player['total_value']:.2f})")
    
    # Generar rankings para estrategia balanceada
    print("\n" + "="*80)
    print("GENERANDO RANKINGS FINALES (Estrategia Balanceada)")
    print(f"Mostrando solo jugadores de temporada {current_season}")
    print("="*80)
    
    df_ranked, cat_scores = ranker.rank_players(df, predictions, strategy='balanced', top_n=200, filter_season=current_season)
    
    # Imprimir top jugadores
    ranker.print_top_players(df_ranked, n=30)
    
    # Guardar draft board
    ranker.generate_draft_board(df, predictions, strategy='balanced', output_file='data/draft_board.csv', filter_season=current_season)
    
    # Guardar en base de datos
    print("Guardando rankings en base de datos...")
    for i, (idx, row) in enumerate(df_ranked.iterrows()):
        pred_data = {
            'player_id': int(row['player_id']),
            'player_name': row['player_name'],
            'season': season,
            'fg_pct': float(predictions[i, 0]) if predictions is not None else float(row['fg_pct']),
            'ft_pct': float(predictions[i, 1]) if predictions is not None else float(row['ft_pct']),
            'three_pm': float(predictions[i, 2]) if predictions is not None else float(row['three_pm']),
            'pts': float(predictions[i, 3]) if predictions is not None else float(row['pts']),
            'reb': float(predictions[i, 4]) if predictions is not None else float(row['reb']),
            'ast': float(predictions[i, 5]) if predictions is not None else float(row['ast']),
            'stl': float(predictions[i, 6]) if predictions is not None else float(row['stl']),
            'blk': float(predictions[i, 7]) if predictions is not None else float(row['blk']),
            'rank': int(row['rank']),
            'scores': json.dumps({cat: float(row[f'z_{cat}']) for cat in ranker.categories}),
            'strategy': 'balanced'
        }
        db.save_predictions(pred_data)
    
    print("✓ Rankings guardados en base de datos")
    
    return df_ranked
