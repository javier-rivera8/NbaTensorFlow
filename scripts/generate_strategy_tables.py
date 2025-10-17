"""
Genera tablas de ranking (CSV + Markdown) para todas las estrategias definidas
en `src/rank.py` a partir de `data/draft_board.csv`.

Salida:
- data/strategy_rankings/{strategy}_ranking.csv
- data/strategy_rankings/{strategy}_ranking.md

Uso: ejecutar desde la raíz del proyecto (python scripts/generate_strategy_tables.py)
"""
import os
import sys
import pandas as pd

# Asegurar que la raíz del proyecto esté en sys.path para poder importar src
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src.rank import FantasyRanker


def ensure_dir(path):
    if not os.path.exists(path):
        os.makedirs(path, exist_ok=True)


def df_to_markdown_table(df, title=None, max_rows=50):
    md = []
    if title:
        md.append(f"## {title}\n")

    # Limit rows for markdown readability
    df_display = df.head(max_rows)

    # Header
    md.append("| " + " | ".join(df_display.columns) + " |")
    md.append("|" + "---|" * len(df_display.columns))

    # Rows
    for _, row in df_display.iterrows():
        values = [str(row[c]) for c in df_display.columns]
        md.append("| " + " | ".join(values) + " |")

    if len(df) > max_rows:
        md.append(f"\n*Mostrando {max_rows} de {len(df)} filas.*")

    return "\n".join(md)


def main():
    base_csv = os.path.join('data', 'draft_board.csv')
    out_dir = os.path.join('data', 'strategy_rankings')
    ensure_dir(out_dir)

    if not os.path.exists(base_csv):
        print(f"✗ No se encontró {base_csv}. Ejecuta el pipeline de datos primero.")
        return

    df = pd.read_csv(base_csv)

    # Normalizar nombres de columnas si vienen con prefijos Z_
    # Se asume que draft_board.csv ya incluye Z_* columnas

    ranker = FantasyRanker()

    strategies = list(ranker.punt_strategies.keys())

    summary = []

    for strategy in strategies:
        # Para cada estrategia, recalcular total_value usando las Z columnas del CSV
        df_work = df.copy()

        # Mapear categorías del ranker a las columnas Z_{name}
        z_cols = {}
        for cat, pretty in zip(ranker.categories, ranker.category_names):
            col_name = f'Z_{pretty}'
            # Algunos CSVs usan Z_3PM o Z_3PM vs Z_3PM; ya están en draft_board.csv
            if col_name in df_work.columns:
                z_cols[cat] = col_name
            else:
                # intentar nombres alternativos
                alt = 'Z_' + cat.upper()
                if alt in df_work.columns:
                    z_cols[cat] = alt

        # Crear columnas z_{cat} como se espera en ranker
        for cat in ranker.categories:
            src_col = z_cols.get(cat)
            if src_col:
                df_work[f'z_{cat}'] = df_work[src_col]
            else:
                # Si falta, rellenar con 0
                df_work[f'z_{cat}'] = 0.0

        # Calcular punt value con las categorías definidas por la estrategia
        punt_cats = ranker.punt_strategies.get(strategy, [])
        df_value = ranker.calculate_punt_value(df_work, punt_cats)

        # Ordenar y guardar CSV
        df_value = df_value.sort_values('total_value', ascending=False).reset_index(drop=True)
        df_value['rank'] = df_value.index + 1

        csv_path = os.path.join(out_dir, f"{strategy}_ranking.csv")
        md_path = os.path.join(out_dir, f"{strategy}_ranking.md")

        # Seleccionar columnas para exportar
        export_cols = ['rank', 'player_name', 'team', 'total_value', 'avg_value'] + [f'z_{c}' for c in ranker.categories]
        export_cols = [c for c in export_cols if c in df_value.columns]

        df_value[export_cols].to_csv(csv_path, index=False)

        # Generar Markdown (limitado a 100 filas para legibilidad)
        md_title = f"Ranking - {strategy} ({len(df_value)} jugadores)"
        md_table = df_to_markdown_table(df_value[export_cols], title=md_title, max_rows=100)
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(f"# {md_title}\n\n")
            f.write(md_table)

        summary.append((strategy, csv_path, md_path, len(df_value)))

        print(f"✓ Generado: {strategy} → {csv_path} ({len(df_value)} filas)")

    print('\nResumen:')
    for s, c, m, n in summary:
        print(f" - {s}: CSV={c}, MD={m}, filas={n}")


if __name__ == '__main__':
    main()
