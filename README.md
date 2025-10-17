# NBA Fantasy Draft Helper con TensorFlow

Proyecto para analizar y predecir estadísticas de jugadores de NBA usando TensorFlow y PostgreSQL (Neon) para optimizar el draft de fantasy basketball en formato H2H Categories.

## Categorías Fantasy

- FG% (Field Goal Percentage)
- FT% (Free Throw Percentage)
- 3PM (3-Pointers Made)
- PTS (Points)
- REB (Rebounds)
- AST (Assists)
- STL (Steals)
- BLK (Blocks)

## Estructura del Proyecto

```
NbaTensorFlow/
├── src/
│   ├── fetch_data.py      # Obtener datos de NBA API
│   ├── db.py              # Conexión y operaciones con PostgreSQL
│   ├── preprocess.py      # Preprocesamiento de datos
│   ├── model.py           # Modelo TensorFlow
│   └── rank.py            # Sistema de ranking para draft
├── data/                  # Datos locales (cache)
├── models/                # Modelos entrenados
├── sql/                   # Scripts SQL
├── requirements.txt
└── main.py               # Script principal
```

## Setup

1. Instalar dependencias:

```bash
pip install -r requirements.txt
```

2. Configurar variables de entorno (crear `.env`):

```
DATABASE_URL=postgresql://neondb_owner:npg_Y1j9tJFSPWUl@ep-aged-scene-ad93b05m-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require
```

3. Inicializar la base de datos:

```bash
python src/db.py
```

4. Obtener datos de jugadores:

```bash
python src/fetch_data.py
```

5. Entrenar modelo y generar rankings:

```bash
python main.py
```

## Estrategia Punt

El sistema analiza automáticamente qué categorías "puntear" (sacrificar) basándose en:

- Escasez de estadísticas
- Correlaciones entre categorías
- Maximización de valor en categorías objetivo
