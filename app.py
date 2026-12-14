from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

CARPETA = Path(__file__).parent
POBLACION_MINIMA = 200
RADIO_TIERRA_KM = 6371
ROJO = "#d62728"
AZUL = "#1f77b4"
VERDE = "#2ca02c"
AMARILLO = "#ffd500"

st.set_page_config(page_title="¿Dónde pongo la próxima preparatoria?", layout="wide")


@st.cache_data
def cargar_datos():
    localidades = pd.read_csv(CARPETA / "localidades_yucatan.csv", encoding="utf-8")
    preparatorias = pd.read_csv(CARPETA / "preparatorias_yucatan.csv", encoding="utf-8")
    return localidades, preparatorias


def haversine_km(lat1, lon1, lat2, lon2):
    """Distancia en línea recta, en km, entre puntos dados en grados."""
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    a = (
        np.sin((lat2 - lat1) / 2) ** 2
        + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    )
    return 2 * RADIO_TIERRA_KM * np.arcsin(np.sqrt(a))


def puntos_mapa(datos, color, tamano=700):
    return datos[["lat", "lon"]].assign(color=color, tamano=tamano)


def leyenda(color, texto):
    return f'<span style="color:{color}">●</span> {texto}'


localidades, preparatorias = cargar_datos()

st.title("¿Dónde pongo la próxima preparatoria?")

radio_km = st.slider(
    "Una prepa queda lejos a partir de (km)", min_value=1, max_value=20, value=5
)

nombres = localidades["localidad"] + ", " + localidades["municipio"]
# Orden alfabético sin que los acentos manden los nombres al final.
orden = nombres.str.normalize("NFKD").str.encode("ascii", "ignore").str.decode("ascii")
opciones = orden[localidades["poblacion"] >= POBLACION_MINIMA].str.lower().sort_values().index
elegida = st.selectbox(
    "¿En qué localidad colocas la prepa nueva?",
    opciones.tolist(),
    index=None,
    format_func=lambda i: nombres[i],
    placeholder="Elige una localidad",
)

km_nueva = localidades["km_prepa"]
if elegida is not None:
    prepa_nueva = localidades.loc[[elegida]]
    km_a_prepa_nueva = haversine_km(
        localidades["lat"],
        localidades["lon"],
        localidades.at[elegida, "lat"],
        localidades.at[elegida, "lon"],
    )
    km_nueva = np.minimum(localidades["km_prepa"], km_a_prepa_nueva)

lejos_hoy = localidades["km_prepa"] > radio_km
lejos_despues = km_nueva > radio_km
acercadas = localidades[lejos_hoy & ~lejos_despues]
lejanas = localidades[lejos_despues]

jovenes_hoy = localidades.loc[lejos_hoy, "jovenes_15a17"].sum()
jovenes_despues = lejanas["jovenes_15a17"].sum()

col_hoy, col_despues, col_acercados = st.columns(3)
col_hoy.metric("Jóvenes lejos hoy", f"{jovenes_hoy:,}")
col_despues.metric("Jóvenes lejos con la prepa nueva", f"{jovenes_despues:,}")
col_acercados.metric("Jóvenes que acercaste", f"{jovenes_hoy - jovenes_despues:,}")
st.caption("Jóvenes de 15 a 17 años. Las distancias son en línea recta, no por carretera.")

# El orden importa: lo último se dibuja encima.
capas = [puntos_mapa(lejanas, ROJO), puntos_mapa(preparatorias, AZUL)]
textos = [
    leyenda(ROJO, f"Localidades a más de {radio_km} km de una prepa ({len(lejanas):,})"),
    leyenda(AZUL, f"Preparatorias ({len(preparatorias):,})"),
]
if elegida is not None:
    capas += [puntos_mapa(acercadas, VERDE), puntos_mapa(prepa_nueva, AMARILLO, 1500)]
    textos += [
        leyenda(VERDE, f"Localidades que acercaste ({len(acercadas):,})"),
        leyenda(AMARILLO, "Prepa nueva"),
    ]

st.markdown(" &nbsp;&nbsp; ".join(textos), unsafe_allow_html=True)
st.map(
    pd.concat(capas, ignore_index=True),
    latitude="lat",
    longitude="lon",
    color="color",
    size="tamano",
    zoom=7,
    height=600,
)
