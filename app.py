import streamlit as st
import json
import os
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
    border: 1px solid rgba(212, 175, 55, 0.28);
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

div.stButton > button {
    background: linear-gradient(90deg, #B38728, #D4AF37) !important;
    color: #0B0D12 !important;
    font-weight: 700 !important;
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
        "imagen": "https://unsplash.com"
    },
    {
        "id": 2,
        "nombre": "Khamrah",
        "marca": "Lattafa",
        "genero": "Unisex",
        "aroma": "Dulce / Vainilla",
        "notas": "Canela, nuez moscada, dátiles, praliné y vainilla licorosa (inspirado en Angels' Share).",
        "precio": 42990,
        "imagen": "https://unsplash.com"
    },
    {
        "id": 3,
        "nombre": "Hawas Ice",
        "marca": "Rasasi",
        "genero": "Hombre",
        "aroma": "Fresco / Cítrico",
        "notas": "Manzana fresca, limón italiano, menta helada y ámbar limpio de altísima duración.",
        "precio": 48990,
        "imagen": "https://unsplash.com"
    },
    {
        "id": 4,
        "nombre": "Club de Nuit Intense Man",
        "marca": "Armaf",
        "genero": "Hombre",
        "aroma": "Intenso / Amaderado",
        "notas": "Limón, piña ahumada, abedul y almizcle (inspirado en Creed Aventus).",
        "precio": 39990,
        "imagen": "https://unsplash.com"
    },
    {
        "id": 5,
        "nombre": "Delilah",
        "marca": "Maison Alhambra",
        "genero": "Mujer",
        "aroma": "Floral / Frutal",
        "notas": "Rosa turca, lichi, ruibarbo y almizcle blanco elegante (inspirado en Parfums de Marly Delina).",
        "precio": 32990,
        "imagen": "https://unsplash.com"
    },
    {
        "id": 6,
        "nombre": "9PM",
        "marca": "Afnan",
        "genero": "Hombre",
        "aroma": "Dulce / Vainilla",
        "notas": "Manzana, canela, flor de azahar, vainilla y haba tonka ideal para salir de noche.",
        "precio": 38990,
        "imagen": "https://unsplash.com"
    }
]

def cargar_catalogo():
    if os.path.exists(ARCHIVO_CATALOGO):
        with open(ARCHIVO_CATALOGO, "r", encoding="utf-8") as f:
            return json.load(f)
    guardar_catalogo(PERFUMES_BASE)
    return PERFUMES_BASE

def guardar_catalogo(lista):
    with open(ARCHIVO_CATALOGO, "w", encoding="utf-8") as f:
        json.dump(lista, f, ensure_ascii=False, indent=2)
    if "GITHUB_TOKEN" in st.secrets and "GITHUB_REPO" in st.secrets:
        try:
            token = st.secrets["GITHUB_TOKEN"]
            repo = st.secrets["GITHUB_REPO"]
            url = f"https://github.com{repo}/contents/{ARCHIVO_CATALOGO}"
            headers = {"Authorization": f"token {token}", "Accept": "application/vnd.github.v3+json"}
            r = requests.get(url, headers=headers)
            sha = r.json().get("sha") if r.status_code == 200 else None
            contenido_b64 = base64.b64encode(json.dumps(lista, ensure_ascii=False, indent=2).encode("utf-8")).decode("utf-8")
            payload = {"message": "Actualizar catalogo Tienda Venus", "content": contenido_b64}
            if sha:
                payload["sha"] = sha
            requests.put(url, headers=headers, json=payload)
        except Exception:
            pass

def imagen_a_base64(archivo_subido):
    img = Image.open(archivo_subido)
    img.thumbnail((600, 600))
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")
    buffer = BytesIO()
    img.save(buffer, format="JPEG", quality=82)
    b64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
    return f"data:image/jpeg;base64,{b64}"

catalogo = cargar_catalogo()
if "carrito" not in st.session_state:
    st.session_state.carrito = []

st.markdown("""
<div class="hero-banner">
    <h1 class="hero-title">✨ TIENDA VENUS</h1>
</div>
""", unsafe_allow_html=True)

with st.expander("🤖 Asesor de Fragancias IA — ¿No sabes cuál elegir? Cuéntame qué estilo buscas", expanded=False):
    consulta_ia = st.text_input("Ej: Busco un perfume de mujer dulce que dure todo el día, o uno de hombre fresco para verano...")
    if st.button("✨ Pedir recomendación", use_container_width=True):
        if consulta_ia.strip():
            with st.spinner("Analizando nuestras fragancias disponibles..."):
                resumen_stock = "\n".join([
                    f"- {p['nombre']} ({p['marca']}) | Género: {p['genero']} | Aroma: {p['aroma']} | Precio: ${p['precio']:,} CLP | Notas: {p['notas']}"
                    for p in catalogo
                ])
                prompt = f"""
Eres el asesor experto en perfumería árabe de TIENDA VENUS en Chile.
Recomienda 2 o 3 opciones exactas de nuestro inventario disponible según lo que pide el cliente.
Responde con tono elegante, cercano, directo y menciona los precios en CLP.
Inventario disponible en TIENDA VENUS:
{resumen_stock}

Consulta del cliente: {consulta_ia}
"""
                try:
                    resp = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
                    st.info(resp.text)
                except Exception:
                    try:
                        resp = client.models.generate_content(model="gemini-3.8-flash", contents=prompt)
                        st.info(resp.text)
                    except Exception:
                        st.warning("Nuestro asesor está ocupado en este momento. Explora las tarjetas de abajo o escríbenos directo por WhatsApp.")

col_busq, col_gen, col_aro = st.columns([2, 1, 1])
with col_busq:
    busqueda = st.text_input("🔍 Buscar por nombre, marca o notas...", placeholder="Ej: Yara, Lattafa, Hawas, vainilla...")
with col_gen:
    filtro_genero = st.selectbox("👤 Género", ["Todos", "Mujer", "Hombre", "Unisex"])
with col_aro:
    filtro_aroma = st.selectbox("🌿 Estilo de Aroma", ["Todos", "Dulce / Vainilla", "Floral / Frutal", "Fresco / Cítrico", "Intenso / Amaderado"])

perfumes_filtrados = []
for p in catalogo:
    coincide_texto = (
        busqueda.lower() in p["nombre"].lower()
        or busqueda.lower() in p["marca"].lower()
        or busqueda.lower() in p["notas"].lower()
    )
    coincide_genero = (filtro_genero == "Todos" or p["genero"] == filtro_genero)
    coincide_aroma = (filtro_aroma == "Todos" or p["aroma"] == filtro_aroma)
    if coincide_texto and coincide_genero and coincide_aroma:
        perfumes_filtrados.append(p)
        
st.write("")

if not perfumes_filtrados:
    st.warning("No encontramos fragancias con ese filtro. Prueba seleccionando 'Todos'.")
else:
    cols = st.columns(3)
    for idx, perfume in enumerate(perfumes_filtrados):
        with cols[idx % 3]:
            st.markdown('<div class="perfume-card">', unsafe_allow_html=True)
            st.image(perfume["imagen"], use_container_width=True)
            st.markdown(f"""
                <div style="margin-top: 8px;">
                    <span class="badge-genero">{perfume['genero']}</span>
                    <span class="badge-aroma">{perfume['aroma']}</span>
                </div>
                <div class="marca-txt">{perfume['marca']}</div>
                <div class="nombre-txt">{perfume['nombre']}</div>
                <div class="notas-txt">{perfume['notas']}</div>
                <div class="precio-txt">${perfume['precio']:,} CLP</div>
            """.replace(",", "."), unsafe_allow_html=True)

            if st.button("🛒 Agregar al pedido", key=f"add_{perfume['id']}_{idx}", use_container_width=True):
                st.session_state.carrito.append(perfume)
                st.toast(f"✅ {perfume['nombre']} agregado a tu pedido")
            st.markdown('</div>', unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 🛍️ Tu Pedido")
    if not st.session_state.carrito:
        st.caption("Aún no agregas fragancias. Toca **'🛒 Agregar al pedido'** en cualquier perfume.")
    else:
        total = 0
        for i, item in enumerate(st.session_state.carrito):
            c1, c2 = st.columns([4, 1])
            c1.write(f"**{item['nombre']}** — `${item['precio']:,}`".replace(",", "."))
            if c2.button("✖", key=f"del_cart_{i}"):
                st.session_state.carrito.pop(i)
                st.rerun()
            total += item["precio"]

        st.divider()
        st.markdown(f"### Total: `${total:,} CLP`".replace(",", "."))

        lineas_wsp = [f"• {x['nombre']} ({x['marca']}) - ${x['precio']:,}".replace(",", ".") for x in st.session_state.carrito]
        texto_wsp = (
            "Hola TIENDA VENUS ✨, quiero pedir estas fragancias:\n\n"
            + "\n".join(lineas_wsp)
            + f"\n\n*Total estimado: ${total:,} CLP*".replace(",", ".")
        )
        link_wsp = "https://wa.me" + WHATSAPP_TIENDA + "?text=" + urllib.parse.quote(texto_wsp)
        st.link_button("📲 Enviar pedido por WhatsApp", link_wsp, type="primary", use_container_width=True)

        if st.button("🗑️ Vaciar carrito", use_container_width=True):
            st.session_state.carrito = []
            st.rerun()

    st.divider()
    with st.expander("🔒 Acceso Dueño (Subir / Editar)"):
        clave_dueno = st.text_input("Contraseña", type="password", key="pass_venus")
        if clave_dueno == "venus2026":
            st.success("Panel de Administración activo")
            st.subheader("➕ Subir Perfume Nuevo")
            with st.form("form_nuevo_perfume", clear_on_submit=True):
                nuevo_nombre = st.text_input("Nombre del perfume (ej. Yara Moi)")
                nueva_marca = st.text_input("Marca / Casa (ej. Lattafa)")
                nuevo_genero = st.selectbox("Género", ["Mujer", "Hombre", "Unisex"])
                nuevo_aroma = st.selectbox("Tipo de aroma", ["Dulce / Vainilla", "Floral / Frutal", "Fresco / Cítrico", "Intenso / Amaderado"])
                nuevas_notas = st.text_area("Descripción / Notas o inspiración")
                nuevo_precio = st.number_input("Precio en CLP", min_value=1000, step=1000, value=35000)
                foto_subida = st.file_uploader("Sube la foto del frasco (JPG/PNG)", type=["jpg", "jpeg", "png", "webp"])
                guardar_btn = st.form_submit_button("✨ Publicar en Tienda Venus")

                if guardar_btn:
                    if nuevo_nombre and nueva_marca and foto_subida:
                        img_b64 = imagen_a_base64(foto_subida)
                        nuevo_id = max([x["id"] for x in catalogo], default=0) + 1
                        catalogo.append({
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
st.markdown("⚡ Tienda digital interactiva con IA creada por **Bastián** — WhatsApp: **+56 9 3738 5138**")
