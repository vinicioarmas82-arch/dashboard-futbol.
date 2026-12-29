
# Dashboard Profesional de Fútbol

## Requisitos
- Python 3.10 o superior
- Conexión a internet
- API key de API-Football

## Instalación
1. Descomprime el ZIP.
2. Abre una terminal dentro de la carpeta.
3. Ejecuta:

```bash
pip install -r requirements.txt
streamlit run app.py
```

4. Abre la dirección local que Streamlit muestra. En computadora y celular, ambos dispositivos deben poder acceder al equipo que ejecuta el programa; para usarlo desde cualquier lugar, se puede desplegar en un servicio de hosting.

## API
Crea una cuenta en https://dashboard.api-football.com/register y copia tu API key.
Pégala en el campo del panel izquierdo. No publiques la clave ni la subas a GitHub.

## Ligas de ejemplo
- Premier League: 39
- LaLiga: 140
- Serie A: 135
- Bundesliga: 78
- Ligue 1: 61

La disponibilidad de temporadas y estadísticas varía según liga. El plan gratuito de API-Football anuncia 100 solicitudes diarias. Usa el dashboard con moderación y evita recargarlo repetidamente.

## Alcance de esta primera versión
- Catálogo dinámico de ligas y competiciones disponibles en API-Football para la temporada elegida
- Partidos por liga y fecha
- Últimos cinco resultados de cada equipo
- Goles a favor y en contra en esos cinco partidos
- Predicción del proveedor cuando esté disponible
- Tiros, tiros a puerta, córners y tarjetas del partido cuando la API los proporcione

Las estadísticas históricas detalladas de tiros/córners/tarjetas, el análisis propio de probabilidades y el cálculo de value bet se añadirán en una siguiente versión. No se rellenan datos ausentes con estimaciones.
