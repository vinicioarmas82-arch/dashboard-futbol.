
import os
from datetime import date, timedelta
import requests
import pandas as pd
import streamlit as st

API_URL = "https://v3.football.api-sports.io"

st.set_page_config(page_title="Dashboard Fútbol", page_icon="⚽", layout="wide")

st.markdown("""
<style>
.main {background:#0b1220;color:#eef2ff}
[data-testid="stSidebar"] {background:#111c30}
div[data-testid="stMetric"] {background:#14243b;padding:14px;border-radius:12px}
</style>
""", unsafe_allow_html=True)

st.title("⚽ DASHBOARD PROFESIONAL DE FÚTBOL")
st.caption("Estadísticas, forma reciente y probabilidades · Datos de API-Football")

with st.sidebar:
    st.header("⚙️ Configuración")
    api_key = st.text_input("API-Football API Key", type="password",
        value=os.getenv("API_FOOTBALL_KEY", ""))
    st.caption("Tu clave se usa solo durante esta sesión. No la compartas.")
    season = st.number_input("Temporada", min_value=2020, max_value=2035,
                             value=date.today().year, step=1)
    match_day = st.date_input("Fecha de partidos", value=date.today())
    st.caption("La cobertura y temporadas disponibles dependen de la competición y del plan.")

def api_get(endpoint, params=None):
    if not api_key:
        st.warning("Introduce tu API key en el panel izquierdo para cargar datos.")
        return None
    try:
        response = requests.get(
            f"{API_URL}/{endpoint}",
            headers={"x-apisports-key": api_key},
            params=params or {},
            timeout=25
        )
        response.raise_for_status()
        payload = response.json()
        if payload.get("errors"):
            st.error(f"Error de API: {payload['errors']}")
            return None
        return payload.get("response", [])
    except requests.RequestException as exc:
        st.error(f"No se pudo consultar la API: {exc}")
        return None

def team_last_five(team_id):
    data = api_get("fixtures", {"team": team_id, "last": 5, "season": int(season)})
    rows = []
    for item in data or []:
        goals = item.get("goals") or {}
        teams = item.get("teams") or {}
        home = teams.get("home") or {}
        away = teams.get("away") or {}
        gh, ga = goals.get("home"), goals.get("away")
        if gh is None or ga is None:
            continue
        is_home = home.get("id") == team_id
        gf, gc = (gh, ga) if is_home else (ga, gh)
        result = "V" if gf > gc else ("E" if gf == gc else "D")
        rows.append({
            "Fecha": (item.get("fixture") or {}).get("date", "")[:10],
            "Rival": away.get("name") if is_home else home.get("name"),
            "Marcador": f"{gh}-{ga}",
            "Resultado": result,
            "GF": gf, "GC": gc
        })
    return pd.DataFrame(rows)

def show_team_form(team):
    team_id = team.get("id")
    df = team_last_five(team_id)
    st.subheader(f"Últimos partidos: {team.get('name')}")
    if df.empty:
        st.info("No hay datos suficientes disponibles para mostrar los últimos cinco partidos.")
        return
    wins = int((df["Resultado"] == "V").sum())
    draws = int((df["Resultado"] == "E").sum())
    losses = int((df["Resultado"] == "D").sum())
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Victorias", wins)
    c2.metric("Empates", draws)
    c3.metric("Derrotas", losses)
    c4.metric("Goles (F/C)", f"{df.GF.sum()} / {df.GC.sum()}")
    st.dataframe(df, use_container_width=True, hide_index=True)

if not api_key:
    st.info("Para empezar, crea una cuenta gratuita en API-Football y pega tu API key en el panel izquierdo.")
    st.markdown("[Crear cuenta y obtener API key](https://dashboard.api-football.com/register)")
    st.markdown("[Consultar planes y límites](https://www.api-football.com/pricing)")
    st.stop()

# Carga dinámica de competiciones disponibles en la API para la temporada elegida.
league_payload = api_get("leagues", {"season": int(season)})
league_options = {}
for item in league_payload or []:
    league = item.get("league") or {}
    country = item.get("country") or {}
    seasons = item.get("seasons") or []
    active = any(s.get("year") == int(season) for s in seasons)
    if league.get("id") and league.get("name") and active:
        label = f"{league.get('name')} — {country.get('name', 'Internacional')} (ID {league.get('id')})"
        league_options[label] = int(league["id"])

if not league_options:
    st.error("La API no devolvió ligas para esta temporada. Comprueba la clave, el plan y la temporada.")
    st.stop()

st.subheader("🌍 Todas las ligas disponibles")
selected_league_label = st.selectbox(
    "Selecciona una competición",
    list(league_options.keys()),
    index=next((i for i, key in enumerate(league_options) if "Premier League" in key), 0)
)
league_id = league_options[selected_league_label]

st.subheader("📅 Partidos de la fecha")
fixtures = api_get("fixtures", {
    "league": int(league_id), "season": int(season),
    "date": match_day.isoformat(), "timezone": "America/Guayaquil"
})

if not fixtures:
    st.warning("No se encontraron partidos para esa liga y fecha, o la competición no está cubierta.")
    st.stop()

options = {}
for f in fixtures:
    fx = f.get("fixture") or {}
    teams = f.get("teams") or {}
    home = (teams.get("home") or {}).get("name", "Local")
    away = (teams.get("away") or {}).get("name", "Visitante")
    status = (fx.get("status") or {}).get("short", "")
    goals = f.get("goals") or {}
    score = f"{goals.get('home') if goals.get('home') is not None else '-'} : {goals.get('away') if goals.get('away') is not None else '-'}"
    label = f"{home} vs {away} · {score} · {status}"
    options[label] = f

selected_label = st.selectbox("Selecciona un partido", list(options.keys()))
match = options[selected_label]
fixture_id = (match.get("fixture") or {}).get("id")
teams = match.get("teams") or {}
home = teams.get("home") or {}
away = teams.get("away") or {}

st.divider()
left, right = st.columns(2)
with left:
    st.subheader(f"🏠 {home.get('name')}")
    show_team_form(home)
with right:
    st.subheader(f"✈️ {away.get('name')}")
    show_team_form(away)

st.divider()
st.subheader("📊 Predicción del proveedor")
prediction = api_get("predictions", {"fixture": fixture_id})
if prediction:
    pred = prediction[0]
    percent = (pred.get("predictions") or {}).get("percent") or {}
    a,b,c = st.columns(3)
    a.metric("Victoria local", percent.get(" home", percent.get("home", "N/D")))
    b.metric("Empate", percent.get("draw", "N/D"))
    c.metric("Victoria visitante", percent.get("away", "N/D"))
    st.caption((pred.get("predictions") or {}).get("advice") or "El proveedor no entregó una recomendación.")
else:
    st.info("Predicción no disponible para este encuentro.")

st.subheader("🎯 Estadísticas del partido")
stats = api_get("fixtures/statistics", {"fixture": fixture_id})
if stats:
    stat_rows = []
    for team_stats in stats:
        team_name = (team_stats.get("team") or {}).get("name", "Equipo")
        values = {x.get("type"): x.get("value") for x in (team_stats.get("statistics") or [])}
        stat_rows.append({"Equipo": team_name, **values})
    df_stats = pd.DataFrame(stat_rows)
    wanted = [x for x in ["Equipo","Total Shots","Shots on Goal","Corner Kicks",
                          "Yellow Cards","Red Cards","Ball Possession"] if x in df_stats.columns]
    if wanted:
        st.dataframe(df_stats[wanted], use_container_width=True, hide_index=True)
    else:
        st.dataframe(df_stats, use_container_width=True, hide_index=True)
else:
    st.info("Las estadísticas detalladas pueden no estar disponibles antes del inicio o en algunas ligas.")

st.caption("Aviso: las probabilidades son estimaciones del proveedor, no garantías. Verifica cobertura, fecha y disponibilidad antes de tomar decisiones.")
