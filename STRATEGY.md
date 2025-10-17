# Estrategia de Fantasy Basketball H2H Categories

## Formato: Head-to-Head Categories (H2H)

En este formato compites semanalmente contra otro equipo en 8 categorías:

- **FG%** - Field Goal Percentage
- **FT%** - Free Throw Percentage
- **3PM** - 3-Pointers Made
- **PTS** - Points
- **REB** - Rebounds
- **AST** - Assists
- **STL** - Steals
- **BLK** - Blocks

Ganas la semana si superas a tu oponente en la mayoría de categorías (5 de 8).

## Estrategia "Punt" (Sacrificar Categorías)

### ¿Qué es Punt?

"Punt" significa **sacrificar intencionalmente 1-2 categorías** para dominar el resto. Es la estrategia más efectiva en H2H Categories porque:

1. **Maximiza valor en draft**: Jugadores "malos" en categorías punted valen más
2. **Reduce competencia**: Menos managers buscan el mismo tipo de jugador
3. **Aumenta especialización**: Tu equipo es extremadamente fuerte en 6-7 categorías

### Estrategias Punt Comunes

#### 1. **Punt FG% (Más Popular)**

- **Sacrificas**: Field Goal %
- **Ventajas**:
  - Puedes draftar tiradores de volumen (Westbrook, Harden)
  - Guards que tiran muchos 3s
  - Jugadores con alto uso pero baja eficiencia
- **Dominas**: 3PM, PTS, AST, STL, FT%
- **Ideal para**: Equipos con muchos guards

#### 2. **Punt FT%**

- **Sacrificas**: Free Throw %
- **Ventajas**:
  - Grandes dominantes (Drummond, DeAndre Jordan)
  - Pivots elite en REB/BLK
- **Dominas**: FG%, REB, BLK, PTS
- **Ideal para**: Equipos de bigs/centers

#### 3. **Punt AST**

- **Sacrificas**: Assists
- **Ventajas**:
  - Wings y forwards que no distribuyen
  - Scorers puros
- **Dominas**: FG%, REB, BLK, PTS, FT%
- **Ideal para**: Build de wings/bigs

#### 4. **Punt Percentages (FG% y FT%)**

- **Sacrificas**: Ambos porcentajes
- **Ventajas**:
  - Máxima flexibilidad en draft
  - Puedes tomar cualquier jugador sin preocuparte por eficiencia
  - Enfocas en volumen puro
- **Dominas**: 3PM, PTS, REB, AST, STL, BLK
- **Riesgo**: Solo peleas en 6 categorías

### Cómo el Sistema Rankea Jugadores

#### Z-Score System

El sistema usa **Z-Scores** para comparar jugadores:

```
Z-Score = (Valor del Jugador - Promedio Liga) / Desviación Estándar
```

**Ejemplo**: Si LeBron promedia 25 PTS:

- Promedio liga: 15 PTS
- Desviación: 5 PTS
- Z-Score de LeBron: (25 - 15) / 5 = **+2.0**

Un Z-Score de +2.0 significa que está **2 desviaciones por encima** del promedio.

#### Cálculo de Valor Total

**Sin Punt (Balanceado)**:

```
Valor Total = Z(FG%) + Z(FT%) + Z(3PM) + Z(PTS) + Z(REB) + Z(AST) + Z(STL) + Z(BLK)
```

**Con Punt FG%**:

```
Valor Total = Z(FT%) + Z(3PM) + Z(PTS) + Z(REB) + Z(AST) + Z(STL) + Z(BLK)
              └─ FG% ignorado, suma de solo 7 categorías ─┘
```

### Escasez de Categorías

Algunas categorías son más **escasas** (difíciles de encontrar):

1. **BLK** - Muy escasa (pocos jugadores bloquean bien)
2. **STL** - Escasa
3. **3PM** - Moderada (muchos tiradores modernos)
4. **REB** - Moderada
5. **AST** - Moderada
6. **FT%** - Abundante
7. **FG%** - Abundante
8. **PTS** - Muy abundante (todos los jugadores anotan)

**Regla**: Prioriza categorías escasas en early rounds (BLK, STL, 3PM).

### Correlaciones Entre Categorías

Algunas categorías van juntas naturalmente:

**Positivas** (suben juntas):

- REB ↔ BLK (bigs)
- AST ↔ STL (guards playmakers)
- 3PM ↔ PTS (tiradores)
- FG% ↔ FT% (jugadores eficientes)

**Negativas** (difícil tener ambas altas):

- FG% ↔ 3PM (tiradores bajan FG%)
- REB ↔ AST (bigs vs guards)
- FT% ↔ REB/BLK (bigs tiran mal FT%)

### Recomendaciones de Draft

#### Rounds 1-3 (Elite Tier)

1. Busca jugadores **sin debilidades** (First Rounders)
   - Ejemplos: Giannis, Jokic, Luka, Embiid
2. Define tu punt strategy basada en tu pick

#### Rounds 4-8 (Building Core)

1. **Dobla down** en tu estrategia punt
2. Toma specialists en categorías escasas
3. Evita jugadores que dañen tus categorías objetivo

#### Rounds 9-13 (Depth)

1. Complementa debilidades
2. Upside plays (rookies, jugadores en nuevos roles)
3. Seguros en categorías punted si son elite en las demás

#### Late Rounds

1. **Streaming spots** (jugadores que drops/adds)
2. **Injury stashes** (alto upside cuando regresan)

### Ejemplo de Build: Punt FG%

**Round 1**: Luka Doncic (PG, elite en todo menos FG%)
**Round 2**: Damian Lillard (PG, tirrador volumen, bajo FG%)
**Round 3**: Trae Young (PG, distribuidor, bajo FG%)
**Round 4**: CJ McCollum (SG, scorer, bajo FG%)
**Round 5**: Terry Rozier (PG/SG, 3PM, STL)

**Resultado**:

- ❌ FG%: ~43% (último lugar liga)
- ✅ 3PM: Top 1
- ✅ PTS: Top 1
- ✅ AST: Top 1
- ✅ STL: Top 3
- ✅ FT%: Top 3

Ganas 5-6 categorías cada semana → **Dominas liga**

### Uso del Sistema

El sistema automáticamente:

1. ✅ Calcula Z-Scores de todas las categorías
2. ✅ Compara todas las estrategias punt
3. ✅ Recomienda el mejor draft order por estrategia
4. ✅ Identifica jugadores infravalorados por strategy fit

**Output**: `data/draft_board.csv` con rankings optimizados

### Tips Adicionales

1. **No punt más de 2 categorías**: Muy arriesgado
2. **Comunica tu punt post-draft**: Haz trades para especializarte más
3. **Streaming**: Usa último roster spot para matchup diario
4. **Playoffs**: Considera punt strategies que dominen en playoff schedule

## Referencias

- [HashtagBasketball - Punt Guide](https://hashtagbasketball.com)
- [Basketball Monster - Category Analysis](https://basketballmonster.com)
- [RotoWire - Draft Strategy](https://www.rotowire.com/basketball/)
