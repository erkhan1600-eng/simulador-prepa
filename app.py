from pathlib import Path

import pandas as pd
import streamlit as st

CARPETA = Path(__file__).parent
KM_LIMITE = 5
ROJO = "#d62728"
AZUL = "#1f77b4"

st.set_page_config(page_title="¿Dónde pongo la próxima preparatoria?", layout="wide")


@st.cache_data
def cargar_datos():
    localidades = pd.read_csv(CARPETA / "localidades_yucatan.csv", encoding="utf-8")
    preparatorias = pd.read_csv(CARPETA / "preparatorias_yucatan.csv", encoding="utf-8")
    return localidades, preparatorias


localidades, preparatorias = cargar_datos()
lejanas = localidades[localidades["km_prepa"] > KM_LIMITE]

st.title("¿Dónde pongo la próxima preparatoria?")
st.markdown(
    f":red[●] Localidades a más de {KM_LIMITE} km de una preparatoria ({len(lejanas):,})"
    f" &nbsp;&nbsp; :blue[●] Preparatorias ({len(preparatorias):,})"
)

# Las preparatorias van al final para que se dibujen encima de las localidades.
puntos = pd.concat(
    [
        lejanas[["lat", "lon"]].assign(color=ROJO),
        preparatorias[["lat", "lon"]].assign(color=AZUL),
    ],
    ignore_index=True,
)
st.map(puntos, latitude="lat", longitude="lon", color="color", size=700, zoom=7, height=600)
