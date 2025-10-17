"""
Importa los rankings CSV de `data/strategy_rankings/` a la base de datos.

Para cada archivo CSV por estrategia:
- Busca `player_name` en la tabla `player_stats` para obtener `player_id` y otras stats.
- Crea un registro compatible con `Database.save_predictions` y lo inserta.

Uso: python scripts/import_rankings_to_db.py --season 2024-25
"""
import os
import sys
import argparse
import pandas as pd
import json
import unicodedata

# Asegurar ruta del proyecto
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src.db import Database


def normalize_name(name):
    # Eliminar tildes y normalizar a forma compuesta simple
    if not isinstance(name, str):
        return name
    nfkd = unicodedata.normalize('NFKD', name)
    return ''.join([c for c in nfkd if not unicodedata.combining(c)])


def load_player_stats_map(db, season=None):
    # Devuelve un diccionario name->record (first match). Normaliza nombres.
    records = db.get_all_player_stats(season=season) if season else db.get_all_player_stats()
    mapping = {}
    for r in records:
        name = normalize_name(r.get('player_name', '')).lower()
        mapping[name] = r
    return mapping


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--season', default='2024-25', help='Season tag to store predictions as (default: 2024-25)')
    args = parser.parse_args()

    rankings_dir = os.path.join('data', 'strategy_rankings')
    if not os.path.isdir(rankings_dir):
        print(f"✗ No existe {rankings_dir}. Genera primero los rankings.")
        return

    csv_files = [f for f in os.listdir(rankings_dir) if f.endswith('_ranking.csv')]
    if not csv_files:
        print(f"✗ No se encontraron CSVs en {rankings_dir}")
        return

    db = Database()
    try:
        db.connect()
    except Exception as e:
        print(f"✗ No fue posible conectar a la base de datos: {e}")
        return

    # Crear/verificar tablas por estrategia
    try:
        db.create_strategy_prediction_tables()
    except Exception:
        print("✗ No se pudieron crear/verificar las tablas por estrategia. Abortando.")
        db.close()
        return

    # Cargar mapping de jugadores (temporada actual si existe)
    player_map = load_player_stats_map(db)

    inserted = 0

    for csv in csv_files:
        strategy = csv.replace('_ranking.csv', '')
        table_name = f'predictions_{strategy}'
        path = os.path.join(rankings_dir, csv)
        df = pd.read_csv(path)

        for idx, row in df.iterrows():
            name_raw = row.get('player_name')
            name = normalize_name(name_raw).lower() if pd.notna(name_raw) else ''

            player_record = player_map.get(name)
            if not player_record:
                # intento matching por substring (por si hay acentos o middle names)
                found = None
                for k, rec in player_map.items():
                    if name in k or k in name:
                        found = rec
                        break
                player_record = found

            if not player_record:
                print(f"! Jugador no encontrado en DB: '{name_raw}' — se omite")
                continue

            pred = {
                'player_id': int(player_record.get('player_id')),
                'player_name': player_record.get('player_name'),
                'season': args.season,
                'fg_pct': float(row.get('Z_FG%', 0)) if 'Z_FG%' in row else float(player_record.get('fg_pct', 0)),
                'ft_pct': float(row.get('Z_FT%', 0)) if 'Z_FT%' in row else float(player_record.get('ft_pct', 0)),
                'three_pm': float(row.get('Z_3PM', 0)) if 'Z_3PM' in row else float(player_record.get('three_pm', 0)),
                'pts': float(row.get('Z_PTS', 0)) if 'Z_PTS' in row else float(player_record.get('pts', 0)),
                'reb': float(row.get('Z_REB', 0)) if 'Z_REB' in row else float(player_record.get('reb', 0)),
                'ast': float(row.get('Z_AST', 0)) if 'Z_AST' in row else float(player_record.get('ast', 0)),
                'stl': float(row.get('Z_STL', 0)) if 'Z_STL' in row else float(player_record.get('stl', 0)),
                'blk': float(row.get('Z_BLK', 0)) if 'Z_BLK' in row else float(player_record.get('blk', 0)),
                'rank': int(row.get('rank', 9999)),
                'scores': json.dumps({
                    'total_value': float(row.get('total_value', 0)),
                }),
                'strategy': strategy
            }

            try:
                db.save_prediction_to_table(pred, table_name=table_name)
                inserted += 1
            except Exception as e:
                print(f"✗ Error guardando predicción para {pred['player_name']} en {table_name}: {e}")

    db.close()
    print(f"\n✓ Proceso finalizado. Inserciones: {inserted}")


if __name__ == '__main__':
    main()
