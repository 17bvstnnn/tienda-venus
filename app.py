import streamlit as st
import streamlit.components.v1 as components
import json
import os
import re
import base64
import urllib.parse
import requests
from io import BytesIO
from PIL import Image
from google import genai

st.set_page_config(page_title="TIENDA VENUS", page_icon="V", layout="wide", initial_sidebar_state="expanded")

components.html("""
<script>
const parentDoc = window.parent.document;
if (!parentDoc.getElementById('crimson-particles')) {
    const canvas = parentDoc.createElement('canvas');
    canvas.id = 'crimson-particles';
    canvas.style.position = 'fixed';
    canvas.style.top = '0';
    canvas.style.left = '0';
    canvas.style.width = '100vw';
    canvas.style.height = '100vh';
    canvas.style.pointerEvents = 'none';
    canvas.style.zIndex = '0';
    parentDoc.body.appendChild(canvas);
    const ctx = canvas.getContext('2d');
    let w = canvas.width = window.parent.innerWidth;
    let h = canvas.height = window.parent.innerHeight;
    window.parent.addEventListener('resize', () => { w = canvas.width = window.parent.innerWidth; h = canvas.height = window.parent.innerHeight; });
    const particles = Array.from({length: 55}, (_, idx) => ({ x: Math.random() * w, y: Math.random() * h, r: Math.random() * 2.4 + 0.8, vx: (Math.random() - 0.5) * 0.35, vy: -(Math.random() * 0.55 + 0.15), isRed: idx % 3 === 0, alpha: Math.random() * 0.55 + 0.2 }));
    function draw() {
        ctx.clearRect(0, 0, w, h);
        for (let p of particles) {
            ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
            ctx.fillStyle = p.isRed ? `rgba(200, 16, 46, ${p.alpha})` : `rgba(184, 134, 11, ${p.alpha})`;
            ctx.shadowBlur = 6; ctx.shadowColor = p.isRed ? '#C8102E' : '#D4AF37'; ctx.fill();
            p.x += p.vx; p.y += p.vy;
            if (p.y < -10) { p.y = h + 10; p.x = Math.random() * w; }
            if (p.x < -10) p.x = w + 10; if (p.x > w + 10) p.x = -10;
        }
        requestAnimationFrame(draw);
    }
    draw();
}
setInterval(() => {
    parentDoc.querySelectorAll('.perfume-card').forEach(card => {
        if (card.dataset.tiltBound) return;
        card.dataset.tiltBound = 'true';
        card.addEventListener('mousemove', (e) => {
            const rect = card.getBoundingClientRect();
            const x = (e.clientX - rect.left) / rect.width - 0.5;
            const y = (e.clientY - rect.top) / rect.height - 0.5;
            card.style.transform = `perspective(800px) rotateY(${x * 10}deg) rotateX(${-y * 10}deg) scale(1.02)`;
        });
        card.addEventListener('mouseleave', () => { card.style.transform = 'perspective(800px) rotateY(0deg) rotateX(0deg) scale(1)'; });
    });
}, 800);
</script>
""", height=0)

st.markdown("""
<style>
@import url('https://googleapis.com');
@keyframes darkShimmer { 0% { background-position: -200% center; } 100% { background-position: 200% center; } }
@keyframes marqueeScroll { 0% { transform: translateX(0%); } 100% { transform: translateX(-50%); } }
@keyframes floatCard { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-5px); } }
.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] { background: linear-gradient(180deg, #FFFFFF 0%, #FAF8F6 60%, #F3EFEA 100%) !important; color: #0A0A0A !important; font-family: 'Montserrat', sans-serif !important; font-style: normal !important; }
[data-testid="stSidebar"] { background-color: #0A0A0A !important; border-right: 2px solid #C8102E !important; }
[data-testid="stSidebar"] * { color: #F9FAFB !important; }
[data-testid="stSidebar"] input, [data-testid="stSidebar"] select, [data-testid="stSidebar"] textarea { background-color: #171717 !important; color: #FFFFFF !important; border: 1.5px solid #C8102E !important; }
label, .stTextInput label, .stSelectbox label, .stExpander summary p { color: #0A0A0A !important; font-weight: 900 !important; text-transform: uppercase !important; letter-spacing: 0.06em !important; }
[data-testid="stSidebar"] label, [data-testid="stSidebar"] .stExpander summary p { color: #FFFFFF !important; }
input, select, textarea { background-color: #FFFFFF !important; color: #0A0A0A !important; border: 1.5px solid #1F2937 !important; border-radius: 10px !important; }
.top-announce { background: #0A0A0A; color: #FFFFFF; border-bottom: 3px solid #C8102E; text-align: center; padding: 11px 14px; border-radius: 10px; font-weight: 900; font-size: 0.86rem; letter-spacing: 0.16em; text-transform: uppercase; margin-bottom: 14px; box-shadow: 0 6px 18px rgba(0,0,0,0.2); }
.trust-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 14px; margin-bottom: 1.5rem; position: relative; z-index: 1; }
.trust-box { background: #0A0A0A; border: 1.5px solid #1F2937; border-bottom: 3.5px solid #C8102E; border-radius: 14px; padding: 16px 12px; text-align: center; box-shadow: 0 8px 22px rgba(0,0,0,0.14); animation: floatCard 4s ease-in-out infinite; }
.trust-title { color: #FFFFFF; font-size: 0.86rem; font-weight: 900; letter-spacing: 0.1em; text-transform: uppercase; margin-bottom: 4px; }
.trust-sub { color: #FF3B5C; font-size: 0.74rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.06em; }
.brands-bar { background: #0A0A0A; border-top: 2px solid #C8102E; border-bottom: 2px solid #C8102E; border-radius: 12px; padding: 15px 0; margin-bottom: 1.6rem; overflow: hidden; white-space: nowrap; position: relative; z-index: 1; box-shadow: 0 8px 20px rgba(0,0,0,0.16); }
.brands-track { display: inline-block; animation: marqueeScroll 20s linear infinite; color: #FFFFFF; font-size: 1.08rem; font-weight: 900; letter-spacing: 0.26em; text-transform: uppercase; }
.sec-heading { font-family: 'Montserrat', sans-serif !important; font-size: 1.5rem !important; font-weight: 900 !important; letter-spacing: 0.16em !important; text-transform: uppercase !important; color: #0A0A0A !important; margin: 12px 0 16px 0 !important; text-align: center; }
.perfume-card { position: relative; z-index: 1; background: #FFFFFF; border: 1.5px solid #E5E7EB; border-bottom: 4px solid #0A0A0A; border-radius: 20px; padding: 18px; margin-bottom: 18px; box-shadow: 0 10px 28px rgba(0,0,0,0.07); transition: transform 0.15s ease-out, border-color 0.3s ease, box-shadow 0.3s ease; animation: floatCard 4.5s ease-in-out infinite; }
.perfume-card:hover { border-color: #C8102E; border-bottom-color: #C8102E; box-shadow: 0 18px 40px rgba(200, 16, 46, 0.2); animation-play-state: paused; }
.img-showcase { position: relative; background: #F9FAFB; border-radius: 14px; padding: 10px; text-align: center; height: 270px; display: flex; align-items: center; justify-content: center; overflow: hidden; }
.img-showcase img { border-radius: 10px !important; object-fit: cover !important; height: 250px !important; width: 100% !important; transition: transform 0.4s ease; }
.perfume-card:hover .img-showcase img { transform: scale(1.06); }
.badge-oferta { position: absolute; top: 10px; left: 10px; background: #C8102E; color: #FFFFFF; font-size: 0.76rem; font-weight: 900; padding: 4px 12px; border-radius: 8px; letter-spacing: 0.1em; z-index: 2; text-transform: uppercase; }
.badge-genero { display: inline-block; background: #0A0A0A; color: #FFFFFF; border: 1px solid #C8102E; padding: 3px 12px; border-radius: 999px; font-size: 0.72rem; font-weight: 900; text-transform: uppercase; }
.stars-txt { color: #C8102E; font-size: 0.92rem; margin-top: 10px; letter-spacing: 2px; font-weight: 900; }
.marca-txt { color: #C8102E; font-size: 0.82rem; font-weight: 900; letter-spacing: 0.15em; text-transform: uppercase; margin-top: 5px; }
.nombre-txt { color: #0A0A0A; font-size: 1.24rem; font-weight: 900; text-transform: uppercase; letter-spacing: 0.05em; margin: 4px 0 6px 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.notas-txt { color: #4B5563; font-size: 0.86rem; line-height: 1.45; height: 42px; overflow: hidden; font-weight: 600; }
.precio-antes { color: #9CA3AF; font-size: 0.9rem; text-decoration: line-through; margin-top: 8px; font-weight: 800; }
.precio-txt { font-size: 1.58rem; font-weight: 900; color: #0A0A0A; margin: 0 0 12px 0; }
div.stButton > button { min-height: 58px !important; padding: 14px 18px !important; background: linear-gradient(90deg, #0A0A0A, #262626, #0A0A0A) !important; background-size: 200% auto !important; animation: darkShimmer 4s linear infinite !important; color: #FFFFFF !important; font-family: 'Montserrat', sans-serif !important; font-weight: 900 !important; font-style: normal !important; text-transform: uppercase !important; letter-spacing: 0.12em !important; border: 2px solid #C8102E !important; border-radius: 14px !important; transition: transform 0.2s ease, box-shadow 0.2s ease, background 0.2s ease !important; box-shadow: 0 6px 18px rgba(0, 0, 0, 0.18) !important; }
div.stButton > button:hover { background: #C8102E !important; transform: translateY(-3px) scale(1.03) !important; box-shadow: 0 10px 26px rgba(200, 16, 46, 0.4) !important; }
div.stButton > button p, div.stButton > button span, div.stButton > button div { color: #FFFFFF !important; font-family: 'Montserrat', sans-serif !important; font-weight: 900 !important; font-style: normal !important; text-transform: uppercase !important; letter-spacing: 0.12em !important; font-size: 1.04rem !important; }
</style>
""", unsafe_allow_html=True)

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
ARCHIVO_CATALOGO = "catalogo_venus.json"
WHATSAPP_TIENDA = "569" + "37385138"

PERFUMES_BASE = [
    {"id": 1, "nombre": "Yara (Rosa)", "marca": "Lattafa", "genero": "Mujer", "aroma": "Dulce / Vainilla", "notas": "Orquídea, heliotropo, frutas tropicales y vainilla cremosa estilo malvavisco.", "precio": 34990, "imagen": "https://pexels.com"},
    {"id": 2, "nombre": "Khamrah", "marca": "Lattafa", "genero": "Unisex", "aroma": "Dulce / Vainilla", "notas": "Canela, nuez moscada, dátiles, praliné y vainilla licorosa (inspirado en Angels' Share).", "precio": 42990, "imagen": "https://pexels.com"},
    {"id": 3, "nombre": "Hawas Ice", "marca": "Rasasi", "genero": "Hombre", "aroma": "Fresco / Cítrico", "notas": "Manzana fresca, limón italiano, menta helada y ámbar limpio de altísima duración.", "precio": 48990, "imagen": "https://pexels.com"},
    {"id": 4, "nombre": "Club de Nuit Intense Man", "marca": "Armaf", "genero": "Hombre", "aroma": "Intenso / Amaderado", "notas": "Limón, piña ahumada, abedul y almizcle (inspirado en Creed Aventus).", "precio": 39990, "imagen": "https://pexels.com"},
    {"id": 5, "nombre": "Delilah", "marca": "Maison Alhambra", "genero": "Mujer", "aroma": "Floral / Frutal", "notas": "Rosa turca, lichi, ruibarbo y almizcle blanco elegante (inspirado en Parfums de Marly Delina).", "precio": 32990, "imagen": "https://pexels.com"},
    {"id": 6, "nombre": "9PM", "marca": "Afnan", "genero": "Hombre", "aroma": "Dulce / Vainilla", "notas": "Manzana, canela, flor de azahar, vainilla y haba tonka ideal para salir de noche.", "precio": 38990, "imagen": "https://pexels.com"}
]

def obtener_logo_b64():
    for nombre_arch in ["logo.png", "logo.jpg", "logo.jpeg", "logo.webp"]:
        if os.path.exists(nombre_arch):
            with open(nombre_arch, "rb") as f:
                return base64.b64encode(f.read()).decode("utf-8")
    return ""

def cargar_catalogo():
    if os.path.exists(ARCHIVO_CATALOGO):
        with open(ARCHIVO_CATALOGO, "r", encoding="utf-8") as f:
            datos = json.load(f)
        if datos and not datos[0]["imagen"].startswith("data:image") and "https://pexels.com" not in datos[0]["imagen"]:
            guardar_catalogo(PERFUMES_BASE)
            return PERFUMES_BASE
        return datos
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

def mostrar_tarjeta_perfume(perfume, key_prefix):
    precio_antes = int(perfume["precio"] * 1.25)
    st.markdown('<div class="perfume-card">', unsafe_allow_html=True)
    st.markdown(f'<div class="img-showcase"><span class="badge-oferta">OFERTA</span><img src="{perfume["imagen"]}" /></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="stars-txt">★★★★★ <span style="color:#4B5563;font-size:0.75rem;letter-spacing:0;">100% ORIGINAL</span></div><div class="marca-txt">{perfume["marca"]} • <span class="badge-genero">{perfume["genero"]}</span></div><div class="nombre-txt">{perfume["nombre"]}</div><div class="notas-txt">{perfume["notas"]}</div><div class="precio-antes">${precio_antes:,} CLP</div><div class="precio-txt">${perfume["precio"]:,} CLP</div>'.replace(",", "."), unsafe_allow_html=True)
    if st.button("AGREGAR AL CARRITO", key=f"{key_prefix}_{perfume['id']}", use_container_width=True):
        st.session_state.carrito.append(perfume)
        st.toast(f"{perfume['nombre']} agregado al carrito")
    st.markdown('</div>', unsafe_allow_html=True)

logo_b64 = obtener_logo_b64()
logo_slider_img = f'<img src="data:image/png;base64,{logo_b64}" style="width:155px;height:155px;border-radius:50%;border:3px solid #C8102E;box-shadow:0 0 30px rgba(200,16,46,0.55);" />' if logo_b64 else ""

catalogo = cargar_catalogo()
if "carrito" not in st.session_state:
    st.session_state.carrito = []
if "ia_texto" not in st.session_state:
    st.session_state.ia_texto = ""
if "ia_ids" not in st.session_state:
    st.session_state.ia_ids = []
if "cat_rapida" not in st.session_state:
    st.session_state.cat_rapida = "Todos"

st.markdown('<div class="top-announce">BIENVENIDOS A TIENDA VENUS • RETIRO GRATIS EN IRARRÁZAVAL 651, LOCAL J</div>', unsafe_allow_html=True)

html_banner = f"""
<!DOCTYPE html>
<html>
<head>
<link href="https://googleapis.com" rel="stylesheet">
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ background: transparent; font-family: 'Montserrat', sans-serif; overflow: hidden; }}
.slider-box {{ position: relative; width: 100%; height: 280px; border-radius: 22px; overflow: hidden; border: 2px solid #0A0A0A; border-top: 5px solid #C8102E; box-shadow: 0 14px 35px rgba(0,0,0,0.18); background: #0A0A0A; margin-bottom: 14px; }}
.slide {{ position: absolute; inset: 0; display: flex; align-items: center; justify-content: space-around; padding: 20px 40px; opacity: 0; transform: translateX(40px); transition: all 0.75s cubic-bezier(0.22, 1, 0.36, 1); }}
.slide.active {{ opacity: 1; transform: translateX(0); }}
.s1 {{ background: radial-gradient(circle at 20% 50%, #2B070E 0%, #0A0A0A 70%); }}
.s2 {{ background: radial-gradient(circle at 80% 50%, #261D0D 0%, #0A0A0A 70%); }}
.s3 {{ background: radial-gradient(circle at 50% 50%, #300810 0%, #0A0A0A 75%); }}
.title-main {{ font-family: 'Cinzel', serif; font-size: clamp(2.1rem, 4.5vw, 3.6rem); font-weight: 800; letter-spacing: 0.2em; color: #FFFFFF; }}
.sub-red {{ color: #FF2A4B; font-size: 0.98rem; font-weight: 900; letter-spacing: 0.16em; margin-top: 8px; text-transform: uppercase; }}
.badge-pill {{ display: inline-block; background: #C8102E; color: #FFFFFF; font-size: 1.25rem; font-weight: 900; padding: 10px 26px; border-radius: 999px; margin-top: 14px; letter-spacing: 0.1em; border: 2px solid #FFFFFF; }}
.dots {{ position: absolute; bottom: 12px; left: 50%; transform: translateX(-50%); display: flex; gap: 10px; }}
.dot {{ width: 12px; height: 12px; border-radius: 50%; background: rgba(255,255,255,0.3); cursor: pointer; transition: 0.3s; }}
.dot.active {{ background: #C8102E; width: 32px; border-radius: 99px; }}
.trust-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 14px; }}
.trust-box {{ background: #0A0A0A; border: 1.5px solid #1F2937; border-bottom: 4px solid #C8102E; border-radius: 14px; padding: 13px 10px; text-align: center; }}
.trust-title {{ color: #FFFFFF; font-size: 0.82rem; font-weight: 900; letter-spacing: 0.08em; text-transform: uppercase; margin-bottom: 3px; }}
.trust-sub {{ color: #FF3B5C; font-size: 0.72rem; font-weight: 800; text-transform: uppercase; }}
.brands-bar {{ background: #0A0A0A; border-top: 2px solid #C8102E; border-bottom: 2px solid #C8102E; border-radius: 12px; padding: 12px 0; overflow: hidden; white-space: nowrap; }}
.brands-track {{ display: inline-block; animation: marqueeScroll 18s linear infinite; color: #FFFFFF; font-size: 1rem; font-weight: 900; letter-spacing: 0.25em; }}
@keyframes marqueeScroll {{ 0% {{ transform: translateX(0%); }} 100% {{ transform: translateX(-50%); }} }}
</style>
</head>
<body>
<div class="slider-box">
  <div class="slide s1 active">
    <div>{logo_slider_img}</div>
    <div style="text-align:center;">
      <div class="title-main">TIENDA VENUS</div>
      <div class="sub-red">ALTA PERFUMERÍA ÁRABE • MUJER • HOMBRE • UNISEX</div>
      <div class="badge-pill">FRAGANCIAS DESDE $19.990 CLP</div>
    </div>
  </div>
  <div class="slide s2">
    <div style="text-align:center;">
      <div class="title-main">TIENDA VENUS</div>
      <div class="sub-red">RETIRO EN TIENDA TOTALMENTE GRATIS</div>
      <div class="badge-pill">IRARRÁZAVAL 651, LOCAL J</div>
    </div>
    <div>{logo_slider_img}</div>
  </div>
  <div class="slide s3">
    <div>{logo_slider_img}</div>
    <div style="text-align:center;">
      <div class="title-main">TIENDA VENUS</div>
      <div class="sub-red">LATTAFA • RASASI • ARMAF • AFNAN • AL HARAMAIN</div>
      <div class="badge-pill">PRODUCTOS 100% ORIGINALES Y SELLADOS</div>
    </div>
  </div>
  <div class="dots">
    <div class="dot active" onclick="goSlide(0)"></div>
    <div class="dot" onclick="goSlide(1)"></div>
    <div class="dot" onclick="goSlide(2)"></div>
  </div>
</div>
<div class="trust-grid">
  <div class="trust-box"><div class="trust-title">RETIRO EN TIENDA GRATIS</div><div class="trust-sub">IRARRÁZAVAL 651, LOCAL J</div></div>
  <div class="trust-box"><div class="trust-title">PRODUCTOS 100% ORIGINALES</div><div class="trust-sub">PERFUMERÍA ÁRABE AUTÉNTICA</div></div>
  <div class="trust-box"><div class="trust-title">ALTA FIJACIÓN Y ESTELA</div><div class="trust-sub">FRAGANCIAS DE LARGA DURACIÓN</div></div>
  <div class="trust-box"><div class="trust-title">ASESORÍA PERSONALIZADA</div><div class="trust-sub">ENCUENTRA TU AROMA IDEAL</div></div>
</div>
<div class="brands-bar">
  <div class="brands-track">LATTAFA • RASASI • ARMAF • AFNAN • MAISON ALHAMBRA • AL HARAMAIN • SWISS ARABIAN • LATTAFA • RASASI • ARMAF • AFNAN • MAISON ALHAMBRA • AL HARAMAIN • SWISS ARABIAN • </div>
</div>
<script>
let cur = 0;
const slides = document.querySelectorAll('.slide');
const dots = document.querySelectorAll('.dot');
function goSlide(n) {{
  slides[cur].classList.remove('active');
  dots[cur].classList.remove('active');
  cur = n;
  slides[cur].classList.add('active');
  dots[cur].classList.add('active');
}}
setInterval(() => goSlide((cur + 1) % slides.length), 3800);
</script>
</body>
</html>
"""
components.html(html_banner, height=455)

st.markdown('<div class="sec-heading">EXPLORA POR CATEGORÍA</div>', unsafe_allow_html=True)
c_cat1, c_cat2, c_cat3, c_cat4, c_cat5 = st.columns(5)
if c_cat1.button("TODOS", use_container_width=True):
    st.session_state.cat_rapida = "Todos"
if c_cat2.button("MUJER", use_container_width=True):
    st.session_state.cat_rapida = "Mujer"
if c_cat3.button("HOMBRE", use_container_width=True):
    st.session_state.cat_rapida = "Hombre"
if c_cat4.button("UNISEX", use_container_width=True):
    st.session_state.cat_rapida = "Unisex"
if c_cat5.button("DULCES / NOCHE", use_container_width=True):
    st.session_state.cat_rapida = "Dulce / Vainilla"

with st.expander("ASESOR DE FRAGANCIAS IA — CUÉNTAME QUÉ ESTILO BUSCAS", expanded=False):
    consulta_ia = st.text_input("Ej: Busco un perfume de mujer dulce que dure todo el día, o uno de hombre fresco para verano...")
    if st.button("PEDIR RECOMENDACIÓN", use_container_width=True):
        if consulta_ia.strip():
            with st.spinner("Analizando nuestras fragancias disponibles..."):
                resumen_stock = "\n".join([f"- ID:{p['id']} | {p['nombre']} ({p['marca']}) | Género: {p['genero']} | Aroma: {p['aroma']} | Precio: ${p['precio']:,} CLP | Notas: {p['notas']}" for p in catalogo])
                prompt = f"Eres el asesor experto en perfumería árabe de TIENDA VENUS en Chile (ubicada en Irarrázaval 651, Local J, con retiro en tienda gratis y productos 100% originales). Recomienda 2 o 3 opciones exactas de nuestro inventario disponible según lo que pide el cliente. Responde corto, elegante y menciona los precios en CLP. OBLIGATORIO: Al final del todo de tu respuesta, escribe exactamente una línea con los IDs recomendados en este formato: IDS_RECOMENDADOS: [1, 2]\n\nInventario disponible:\n{resumen_stock}\n\nConsulta del cliente: {consulta_ia}"
                try:
                    resp = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
                    raw_text = resp.text
                except Exception:
                    try:
                        resp = client.models.generate_content(model="gemini-3.8-flash", contents=prompt)
                        raw_text = resp.text
                    except Exception:
                        raw_text = ""
                if raw_text:
                    match = re.search(r"IDS_RECOMENDADOS:\s*\[([^\]]*)\]", raw_text)
                    ids_encontrados = []
                    if match:
                        ids_encontrados = [int(x.strip()) for x in match.group(1).split(",") if x.strip().isdigit()]
                        raw_text = re.sub(r"IDS_RECOMENDADOS:\s*\[[^\]]*\]", "", raw_text).strip()
                    st.session_state.ia_texto = raw_text
                    st.session_state.ia_ids = ids_encontrados
                else:
                    st.warning("Nuestro asesor está ocupado en este momento. Explora las tarjetas de abajo.")

    if st.session_state.ia_texto:
        st.info(st.session_state.ia_texto)
        recomendados = [p for p in catalogo if p["id"] in st.session_state.ia_ids]
        if recomendados:
            st.markdown('<div class="sec-heading">FRAGANCIAS RECOMENDADAS PARA TI</div>', unsafe_allow_html=True)
            cols_ia = st.columns(len(recomendados))
            for i, perf_rec in enumerate(recomendados):
                with cols_ia[i]:
                    mostrar_tarjeta_perfume(perf_rec, f"ia_rec_{i}")

col_busq, col_aro = st.columns([3, 1])
with col_busq:
    busqueda = st.text_input("BUSCAR PERFUME POR NOMBRE, MARCA O NOTAS", placeholder="Ej: Yara, Lattafa, Hawas, Asad, vainilla...")
with col_aro:
    filtro_aroma = st.selectbox("FILTRAR POR AROMA", ["Todos", "Dulce / Vainilla", "Floral / Frutal", "Fresco / Cítrico", "Intenso / Amaderado"])

perfumes_filtrados = []
for p in catalogo:
    coincide_texto = (busqueda.lower() in p["nombre"].lower() or busqueda.lower() in p["marca"].lower() or busqueda.lower() in p["notas"].lower())
    if st.session_state.cat_rapida == "Todos":
        coincide_cat = True
    elif st.session_state.cat_rapida == "Dulce / Vainilla":
        coincide_cat = (p["aroma"] == "Dulce / Vainilla")
    else:
        coincide_cat = (p["genero"] == st.session_state.cat_rapida)
    coincide_aroma = (filtro_aroma == "Todos" or p["aroma"] == filtro_aroma)
    if coincide_texto and coincide_cat and coincide_aroma:
        perfumes_filtrados.append(p)

st.write("")
if not perfumes_filtrados:
    st.warning("No encontramos fragancias con ese filtro. Toca 'TODOS' arriba.")
else:
    cols = st.columns(3)
    for idx, perfume in enumerate(perfumes_filtrados):
        with cols[idx % 3]:
            mostrar_tarjeta_perfume(perfume, f"cat_{idx}")

with st.sidebar:
    if logo_b64:
        st.markdown(f'<div style="text-align:center;margin-bottom:12px;"><img src="data:image/png;base64,{logo_b64}" style="width:115px;height:115px;border-radius:50%;border:2px solid #C8102E;box-shadow:0 0 20px rgba(200,16,46,0.45);" /></div>', unsafe_allow_html=True)
    st.markdown("## TU CARRITO")
    if not st.session_state.carrito:
        st.caption("Aún no agregas fragancias. Toca **'AGREGAR AL CARRITO'** en cualquier perfume.")
    else:
        total = 0
        for i, item in enumerate(st.session_state.carrito):
            c1, c2 = st.columns([4, 1])
            c1.write(f"**{item['nombre']}** — `${item['precio']:,}`".replace(",", "."))
            if c2.button("X", key=f"del_cart_{i}"):
                st.session_state.carrito.pop(i)
                st.rerun()
            total += item["precio"]
        st.divider()
        st.markdown(f"### TOTAL: `${total:,} CLP`".replace(",", "."))
        lineas_wsp = [f"• {x['nombre']} ({x['marca']}) - ${x['precio']:,}".replace(",", ".") for x in st.session_state.carrito]
        texto_wsp = "Hola TIENDA VENUS, quiero pedir estas fragancias:\n\n" + "\n".join(lineas_wsp) + f"\n\n*Total estimado: ${total:,} CLP*".replace(",", ".")
        link_wsp = "https://wa.me" + WHATSAPP_TIENDA + "?text=" + urllib.parse.quote(texto_wsp)
        st.link_button("ENVIAR PEDIDO POR WHATSAPP", link_wsp, type="primary", use_container_width=True)
        if st.button("VACIAR CARRITO", use_container_width=True):
            st.session_state.carrito = []
            st.rerun()

    st.divider()
    with st.expander("ACCESO DUEÑO (SUBIR / EDITAR)"):
        clave_dueno = st.text_input("Contraseña", type="password", key="pass_venus")
        if clave_dueno == "venus2026":
            st.success("Panel de Administración activo")
            st.subheader("SUBIR PERFUME NUEVO")
            with st.form("form_nuevo_perfume", clear_on_submit=True):
                nuevo_nombre = st.text_input("Nombre del perfume (ej. Yara Moi)")
                nueva_marca = st.text_input("Marca / Casa (ej. Lattafa)")
                nuevo_genero = st.selectbox("Género", ["Mujer", "Hombre", "Unisex"])
                nuevo_aroma = st.selectbox("Tipo de aroma", ["Dulce / Vainilla", "Floral / Frutal", "Fresco / Cítrico", "Intenso / Amaderado"])
                nuevas_notas = st.text_area("Descripción / Notas o inspiración")
                nuevo_precio = st.number_input("Precio en CLP", min_value=1000, step=1000, value=35000)
                foto_subida = st.file_uploader("Sube la foto del frasco (JPG/PNG)", type=["jpg", "jpeg", "png", "webp"])
                guardar_btn = st.form_submit_button("PUBLICAR EN TIENDA VENUS")
                if guardar_btn:
                    if nuevo_nombre and nueva_marca and foto_subida:
                        img_b64 = imagen_a_base64(foto_subida)
                        nuevo_id = max([x["id"] for x in catalogo], default=0) + 1
                        catalogo.append({"id": nuevo_id, "nombre": nuevo_nombre.strip(), "marca": nueva_marca.strip(), "genero": nuevo_genero, "aroma": nuevo_aroma, "notas": nuevas_notas.strip() if nuevas_notas.strip() else "Fragancia árabe original de alta fijación.", "precio": int(nuevo_precio), "imagen": img_b64})
                        guardar_catalogo(catalogo)
                        st.success(f"¡{nuevo_nombre} publicado!")
                        st.rerun()
                    else:
                        st.error("Completa el nombre, marca y sube la foto del perfume.")
            st.divider()
            st.subheader("QUITAR PERFUME DEL CATÁLOGO")
            for p in catalogo:
                col_p1, col_p2 = st.columns([3, 1])
                col_p1.caption(f"{p['nombre']} (${p['precio']:,})".replace(",", "."))
                if col_p2.button("BORRAR", key=f"rm_prod_{p['id']}"):
                    catalogo = [x for x in catalogo if x["id"] != p["id"]]
                    guardar_catalogo(catalogo)
                    st.rerun()

st.divider()
st.markdown("<p style='text-align:center;color:#0A0A0A;font-size:0.9rem;font-weight:900;letter-spacing:0.18em;'>TIENDA VENUS • IRARRÁZAVAL 651, LOCAL J • FRAGANCIAS ÁRABES 100% ORIGINALES</p>", unsafe_allow_html=True)
