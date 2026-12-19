import streamlit as st
import json
import os
import re
import base64
import urllib.parse
import requests
from io import BytesIO
from PIL import Image
from google import genai

st.set_page_config(
    page_title="TIENDA VENUS",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://googleapis.com');

.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
    background-color: #0B0D12 !important;
    color: #F5F5F5 !important;
    font-family: 'Plus Jakarta Sans', sans-serif;
}

[data-testid="stSidebar"] {
    background-color: #121620 !important;
    border-right: 1px solid rgba(212, 175, 55, 0.25);
}

.hero-banner {
    background: radial-gradient(circle at top, #221D12 0%, #0B0D12 75%);
    border: 1px solid rgba(212, 175, 55, 0.45);
    border-radius: 18px;
    padding: 2.2rem 1rem;
    text-align: center;
    margin-bottom: 1.5rem;
    box-shadow: 0 10px 35px rgba(0, 0, 0, 0.75);
}

.hero-title {
    font-family: 'Cinzel', serif !important;
    font-size: clamp(2.1rem, 5vw, 3.4rem);
    font-weight: 800;
    letter-spacing: 0.18em;
    background: linear-gradient(90deg, #BF953F, #FCF6BA, #B38728, #FBF5B7, #AA771C);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
}

.perfume-card {
    background: linear-gradient(145deg, #141926 0%, #0E1119 100%);
    border: 1px solid rgba(212, 175, 55, 0.32);
    border-radius: 16px;
    padding: 14px;
    margin-bottom: 12px;
}

.badge-genero {
    display: inline-block;
    background: rgba(212, 175, 55, 0.16);
    color: #F3D98B;
    border: 1px solid rgba(212, 175, 55, 0.45);
    padding: 2px 10px;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 600;
    margin-bottom: 6px;
}

.badge-aroma {
    display: inline-block;
    background: rgba(255, 255, 255, 0.08);
    color: #CBD5E1;
    padding: 2px 10px;
    border-radius: 999px;
    font-size: 0.75rem;
    margin-left: 4px;
    margin-bottom: 6px;
}

.marca-txt {
    color: #D4AF37;
    font-size: 0.78rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    margin-top: 6px;
}

.nombre-txt {
    color: #FFFFFF;
    font-size: 1.15rem;
    font-weight: 700;
    margin: 2px 0 6px 0;
}

.notas-txt {
    color: #94A3B8;
    font-size: 0.85rem;
    line-height: 1.4;
    min-height: 42px;
}

.precio-txt {
    font-size: 1.35rem;
    font-weight: 800;
    color: #FCF6BA;
    margin: 10px 0 8px 0;
}

div.stButton > button, div.stButton > button p, div.stButton > button span {
    background: linear-gradient(90deg, #B38728, #D4AF37) !important;
    color: #0B0D12 !important;
    font-weight: 800 !important;
    border: none !important;
    border-radius: 10px !important;
}
</style>
""", unsafe_allow_html=True)

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
ARCHIVO_CATALOGO = "catalogo_venus.json"
WHATSAPP_TIENDA = "56937385138"

PERFUMES_BASE = [
    {
        "id": 1,
        "nombre": "Yara (Rosa)",
        "marca": "Lattafa",
        "genero": "Mujer",
        "aroma": "Dulce / Vainilla",
        "notas": "Orquídea, heliotropo, frutas tropicales y vainilla cremosa estilo malvavisco.",
        "precio": 34990,
        "imagen": "https://pexels.com"
    },
    {
        "id": 2,
        "nombre": "Khamrah",
        "marca": "Lattafa",
        "genero": "Unisex",
        "aroma": "Dulce / Vainilla",
        "notas": "Canela, nuez moscada, dátiles, praliné y vainilla licorosa (inspirado en Angels' Share).",
        "precio": 42990,
        "imagen": "https://pexels.com"
    },
    {
        "id": 3,
        "nombre": "Hawas Ice",
        "marca": "Rasasi",
        "genero": "Hombre",
        "aroma": "Fresco / Cítrico",
        "notas": "Manzana fresca, limón italiano, menta helada y ámbar limpio de altísima duración.",
        "precio": 48990,
        "imagen": "https://pexels.com"
    },
    {
        "id": 4,
        "nombre": "Club de Nuit Intense Man",
        "marca": "Armaf",
        "genero": "Hombre",
        "aroma": "Intenso / Amaderado",
        "notas": "Limón, piña ahumada, abedul y almizcle (inspirado en Creed Aventus).",
        "precio": 39990,
        "imagen": "https://pexels.com"
    },
    {
        "id": 5,
        "nombre": "Delilah",
        "marca": "Maison Alhambra",
        "genero": "Mujer",
        "aroma": "Floral / Frutal",
        "notas": "Rosa turca, lichi, ruibarbo y almizcle blanco elegante (inspirado en Parfums de Marly Delina).",
        "precio": 32990,
        "imagen": "https://pexels.com"
    },
    {
        "id": 6,
        "nombre": "9PM",
        "marca": "Afnan",
        "genero": "Hombre",
        "aroma": "Dulce / Vainilla",
        "notas": "Manzana, canela, flor de azahar, vainilla y haba tonka ideal para salir de noche.",
        "precio": 38990,
        "imagen": "https://pexels.com"
    }
]

"id": nuevo_id,
                            "nombre": nuevo_nombre.strip(),
                            "marca": nueva_marca.strip(),
                            "genero": nuevo_genero,
                            "aroma": nuevo_aroma,
                            "notas": nuevas_notas.strip() if nuevas_notas.strip() else "Fragancia árabe original de alta fijación.",
                            "precio": int(nuevo_precio),
                            "imagen": img_b64
                        })
                        guardar_catalogo(catalogo)
                        st.success(f"¡{nuevo_nombre} publicado!")
                        st.rerun()
                    else:
                        st.error("Completa el nombre, marca y sube la foto del perfume.")

            st.divider()
            st.subheader("🗑️ Quitar Perfume del Catálogo")
            for p in catalogo:
                col_p1, col_p2 = st.columns([3, 1])
                col_p1.caption(f"{p['nombre']} (${p['precio']:,})".replace(",", "."))
                if col_p2.button("Borrar", key=f"rm_prod_{p['id']}"):
                    catalogo = [x for x in catalogo if x["id"] != p["id"]]
                    guardar_catalogo(catalogo)
                    st.rerun()

st.divider()
st.markdown("<p style='text-align:center;color:#94A3B8;font-size:0.85rem;'>✨ TIENDA VENUS • Fragancias Árabes Exclusivas</p>", unsafe_allow_html=True)
