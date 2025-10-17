-- Tabla para estadísticas de jugadores
CREATE TABLE IF NOT EXISTS player_stats (
    id SERIAL PRIMARY KEY,
    player_id INTEGER NOT NULL,
    player_name VARCHAR(255) NOT NULL,
    season VARCHAR(10) NOT NULL,
    team VARCHAR(10),
    games_played INTEGER,
    minutes_per_game FLOAT,
    
    -- Categorías Fantasy
    fg_pct FLOAT,           -- Field Goal %
    ft_pct FLOAT,           -- Free Throw %
    three_pm FLOAT,         -- 3-Pointers Made per game
    pts FLOAT,              -- Points per game
    reb FLOAT,              -- Rebounds per game
    ast FLOAT,              -- Assists per game
    stl FLOAT,              -- Steals per game
    blk FLOAT,              -- Blocks per game
    
    -- Estadísticas adicionales
    tov FLOAT,              -- Turnovers
    fga FLOAT,              -- Field Goals Attempted
    fgm FLOAT,              -- Field Goals Made
    fta FLOAT,              -- Free Throws Attempted
    ftm FLOAT,              -- Free Throws Made
    
    -- Metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE(player_id, season)
);

-- Índices para búsquedas rápidas
CREATE INDEX IF NOT EXISTS idx_player_name ON player_stats(player_name);
CREATE INDEX IF NOT EXISTS idx_season ON player_stats(season);
CREATE INDEX IF NOT EXISTS idx_player_id ON player_stats(player_id);

-- Tabla para predicciones
CREATE TABLE IF NOT EXISTS player_predictions (
    id SERIAL PRIMARY KEY,
    player_id INTEGER NOT NULL,
    player_name VARCHAR(255) NOT NULL,
    season VARCHAR(10) NOT NULL,
    
    -- Predicciones
    predicted_fg_pct FLOAT,
    predicted_ft_pct FLOAT,
    predicted_three_pm FLOAT,
    predicted_pts FLOAT,
    predicted_reb FLOAT,
    predicted_ast FLOAT,
    predicted_stl FLOAT,
    predicted_blk FLOAT,
    
    -- Ranking
    overall_rank INTEGER,
    category_scores JSONB,
    punt_strategy VARCHAR(50),
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE(player_id, season)
);

CREATE INDEX IF NOT EXISTS idx_predictions_player ON player_predictions(player_id);
CREATE INDEX IF NOT EXISTS idx_predictions_rank ON player_predictions(overall_rank);

-- Tablas separadas por estrategia (si se prefiere tener tablas físicas por estrategia)
-- Estas tablas siguen el mismo esquema básico que `player_predictions`, pero incluyen
-- el nombre de la estrategia en el nombre de la tabla para consultas específicas.
-- Se crean tablas ejemplo; si agregas más estrategias en el código, puedes crear tablas adicionales.

CREATE TABLE IF NOT EXISTS predictions_balanced (
    LIKE player_predictions INCLUDING ALL
);
CREATE TABLE IF NOT EXISTS predictions_punt_fg (
    LIKE player_predictions INCLUDING ALL
);
CREATE TABLE IF NOT EXISTS predictions_punt_ft (
    LIKE player_predictions INCLUDING ALL
);
CREATE TABLE IF NOT EXISTS predictions_punt_points (
    LIKE player_predictions INCLUDING ALL
);
CREATE TABLE IF NOT EXISTS predictions_punt_assists (
    LIKE player_predictions INCLUDING ALL
);
CREATE TABLE IF NOT EXISTS predictions_punt_percentages (
    LIKE player_predictions INCLUDING ALL
);
CREATE TABLE IF NOT EXISTS predictions_punt_big_stats (
    LIKE player_predictions INCLUDING ALL
);
CREATE TABLE IF NOT EXISTS predictions_punt_guard_stats (
    LIKE player_predictions INCLUDING ALL
);

-- Índices para las tablas por estrategia
CREATE INDEX IF NOT EXISTS idx_pred_balanced_player ON predictions_balanced(player_id);
CREATE INDEX IF NOT EXISTS idx_pred_punt_fg_player ON predictions_punt_fg(player_id);
