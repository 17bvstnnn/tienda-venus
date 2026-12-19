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
if (!parentDoc.getElementById('fuchsia-particles')) {
    const canvas = parentDoc.createElement('canvas');
    canvas.id = 'fuchsia-particles';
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
    const particles = Array.from({length: 75}, (_, idx) => ({ x: Math.random() * w, y: Math.random() * h, r: Math.random() * 2.8 + 1.0, vx: (Math.random() - 0.5) * 0.45, vy: -(Math.random() * 0.7 + 0.2), isPink: idx % 2 === 0, alpha: Math.random() * 0.65 + 0.25 }));
    function draw() {
        ctx.clearRect(0, 0, w, h);
        for (let p of particles) {
            ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
            ctx.fillStyle = p.isPink ? `rgba(230, 0, 126, ${p.alpha})` : `rgba(10, 10, 10, ${p.alpha * 0.45})`;
            ctx.shadowBlur = 8; ctx.shadowColor = p.isPink ? '#FF1E90' : '#0A0A0A'; ctx.fill();
            p.x += p.vx; p.y += p.vy;
            if (p.y < -10) { p.y = h + 10; p.x = Math.random() * w; }
            if (p.x < -10) p.x = w + 10; if (p.x > w + 10) p.x = -10;
        }
        requestAnimationFrame(draw);
    }
    draw();
}
setInterval(() => {
    [window.parent.document, window.top.document].forEach(doc => {
        if (!doc) return;
        doc.querySelectorAll('[data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stStatusWidget"], [data-testid="manage-app-button"], .viewerBadge_container__1QSob, [class^="viewerBadge_"], a[href*="streamlit.io"]').forEach(el => {
            el.style.setProperty('display', 'none', 'important');
        });
    });
    parentDoc.querySelectorAll('.perfume-card').forEach(card => {
        if (card.dataset.tiltBound) return;
        card.dataset.tiltBound = 'true';
        card.addEventListener('mousemove', (e) => {
            const rect = card.getBoundingClientRect();
            const x = (e.clientX - rect.left) / rect.width - 0.5;
            const y = (e.clientY - rect.top) / rect.height - 0.5;
            card.style.transform = `perspective(850px) rotateY(${x * 12}deg) rotateX(${-y * 12}deg) scale(1.03)`;
        });
        card.addEventListener('mouseleave', () => { card.style.transform = 'perspective(850px) rotateY(0deg) rotateX(0deg) scale(1)'; });
    });
}, 500);
</script>
""", height=0)

st.markdown("""
<style>
@import url('https://googleapis.com');
@keyframes darkShimmer { 0% { background-position: -200% center; } 100% { background-position: 200% center; } }
@keyframes floatCard { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-7px); } }
@keyframes pulseChat { 0%, 100% { box-shadow: 0 10px 32px rgba(230,0,126,0.28); } 50% { box-shadow: 0 16px 46px rgba(255,30,144,0.7); } }
[data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stStatusWidget"], [data-testid="manage-app-button"], #MainMenu, footer, .viewerBadge_container__1QSob, [class^="viewerBadge_"], a[href*="streamlit.io"] { display: none !important; visibility: hidden !important; height: 0 !important; }
[data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] { display: flex !important; visibility: visible !important; height: auto !important; z-index: 999999 !important; }
.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] { background: linear-gradient(180deg, #FFFFFF 0%, #FFF7FB 60%, #FCEEF6 100%) !important; color: #0A0A0A !important; font-family: 'Montserrat', sans-serif !important; }
[data-testid="stSidebar"] { background-color: #0A0A0A !important; border-right: 4px solid #E6007E !important; }
[data-testid="stSidebar"] * { color: #FFFFFF !important; }
[data-testid="stSidebar"] input, [data-testid="stSidebar"] select, [data-testid="stSidebar"] textarea { background-color: #171717 !important; color: #FFFFFF !important; border: 2px solid #E6007E !important; }
label, .stTextInput label, .stSelectbox label, .stExpander summary p { color: #0A0A0A !important; font-weight: 900 !important; text-transform: uppercase !important; letter-spacing: 0.06em !important; }
[data-testid="stSidebar"] label, [data-testid="stSidebar"] .stExpander summary p { color: #FFFFFF !important; }
input, select, textarea { background-color: #FFFFFF !important; color: #0A0A0A !important; border: 2px solid #E6007E !important; border-radius: 10px !important; }
.top-announce { background: #0A0A0A; color: #FFFFFF; border-bottom: 5px solid #E6007E; text-align: center; padding: 15px; border-radius: 14px; font-weight: 900; font-size: 0.96rem; letter-spacing: 0.18em; text-transform: uppercase; margin-bottom: 14px; box-shadow: 0 8px 24px rgba(230,0,126,0.28); }
.sec-heading { font-family: 'Montserrat', sans-serif !important; font-size: 1.5rem !important; font-weight: 900 !important; letter-spacing: 0.16em !important; text-transform: uppercase !important; color: #0A0A0A !important; margin: 12px 0 16px 0 !important; text-align: center; border-bottom: 4px solid #E6007E; padding-bottom: 8px; }
.advisor-panel { background: #0A0A0A; border: 3.5px solid #E6007E; border-radius: 22px; padding: 20px 18px; color: #FFFFFF; animation: pulseChat 3s infinite ease-in-out; margin-bottom: 14px; }
.advisor-header { display: flex; align-items: center; gap: 12px; border-bottom: 2px solid #E6007E; padding-bottom: 12px; margin-bottom: 12px; }
.chat-icon { background: #E6007E; color: #FFFFFF; width: 54px; height: 54px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 26px; font-weight: 900; box-shadow: 0 0 22px #FF1E90; flex-shrink: 0; }
.advisor-title { font-size: 1.06rem; font-weight: 900; letter-spacing: 0.1em; color: #FFFFFF; text-transform: uppercase; }
.advisor-status { font-size: 0.74rem; font-weight: 800; color: #FF47A3; letter-spacing: 0.12em; text-transform: uppercase; }
.chat-bubble { background: #1A1A1A; border-left: 4px solid #E6007E; padding: 12px 14px; border-radius: 12px; font-size: 0.82rem; color: #F3F4F6; line-height: 1.45; font-weight: 600; margin-bottom: 10px; }
.perfume-card { position: relative; z-index: 1; background: #FFFFFF; border: 2px solid #F3D1E4; border-bottom: 5px solid #E6007E; border-radius: 22px; padding: 18px; margin-bottom: 18px; box-shadow: 0 12px 32px rgba(230,0,126,0.1); transition: transform 0.15s ease-out, border-color 0.3s ease, box-shadow 0.3s ease; animation: floatCard 3.8s ease-in-out infinite; }
.perfume-card:hover { border-color: #E6007E; box-shadow: 0 20px 46px rgba(230, 0, 126, 0.32); animation-play-state: paused; }
.img-showcase { position: relative; background: #FFF9FC; border: 1.5px solid #FCE7F3; border-radius: 14px; padding: 10px; text-align: center; height: 260px; display: flex; align-items: center; justify-content: center; overflow: hidden; }
.img-showcase img { border-radius: 10px !important; object-fit: cover !important; height: 240px !important; width: 100% !important; transition: transform 0.4s ease; }
.perfume-card:hover .img-showcase img { transform: scale(1.07); }
.badge-oferta { position: absolute; top: 10px; left: 10px; background: #E6007E; color: #FFFFFF; font-size: 0.78rem; font-weight: 900; padding: 4px 12px; border-radius: 8px; letter-spacing: 0.1em; z-index: 2; text-transform: uppercase; }
.badge-genero { display: inline-block; background: #0A0A0A; color: #FFFFFF; border: 1.5px solid #E6007E; padding: 3px 11px; border-radius: 999px; font-size: 0.7rem; font-weight: 900; text-transform: uppercase; }
.stars-txt { color: #E6007E; font-size: 0.92rem; margin-top: 8px; letter-spacing: 2px; font-weight: 900; }
.marca-txt { color: #E6007E; font-size: 0.82rem; font-weight: 900; letter-spacing: 0.14em; text-transform: uppercase; margin-top: 4px; }
.nombre-txt { color: #0A0A0A; font-size: 1.2rem; font-weight: 900; text-transform: uppercase; letter-spacing: 0.04em; margin: 4px 0 5px 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.notas-txt { color: #374151; font-size: 0.83rem; line-height: 1.4; height: 40px; overflow: hidden; font-weight: 600; }
.precio-antes { color: #9CA3AF; font-size: 0.88rem; text-decoration: line-through; margin-top: 6px; font-weight: 800; }
.precio-txt { font-size: 1.55rem; font-weight: 900; color: #0A0A0A; margin: 0 0 10px 0; }
div.stButton > button { min-height: 56px !important; padding: 12px 16px !important; background: linear-gradient(90deg, #0A0A0A, #262626, #0A0A0A) !important; background-size: 200% auto !important; animation: darkShimmer 3.5s linear infinite !important; color: #FFFFFF !important; font-family: 'Montserrat', sans-serif !important; font-weight: 900 !important; text-transform: uppercase !important; letter-spacing: 0.1em !important; border: 2.5px solid #E6007E !important; border-radius: 14px !important; transition: transform 0.2s ease, box-shadow 0.2s ease, background 0.2s ease !important; box-shadow: 0 6px 18px rgba(230, 0, 126, 0.24) !important; }
div.stButton > button:hover { background: #E6007E !important; transform: translateY(-3px) scale(1.03) !important; box-shadow: 0 10px 28px rgba(230, 0, 126, 0.55) !important; }
div.stButton > button p, div.stButton > button span, div.stButton > button div { color: #FFFFFF !important; font-family: 'Montserrat', sans-serif !important; font-weight: 900 !important; text-transform: uppercase !important; letter-spacing: 0.1em !important; font-size: 0.98rem !important; }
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
logo_slider_img = f'<img src="data:image/png;base64,{logo_b64}" style="width:325px;height:325px;border-radius:50%;border:6px solid #E6007E;box-shadow:0 0 60px rgba(255,30,144,0.98);animation:logoPulse 2.4s infinite ease-in-out;" />' if logo_b64 else ""
logo_bg_watermark = f'<img src="data:image/png;base64,{logo_b64}" style="position:fixed;top:54%;left:56%;transform:translate(-50%,-50%);width:560px;opacity:0.06;pointer-events:none;z-index:0;border-radius:50%;" />' if logo_b64 else ""

catalogo = cargar_catalogo()
if "carrito" not in st.session_state:
    st.session_state.carrito = []
if "ia_texto" not in st.session_state:
    st.session_state.ia_texto = ""
if "ia_ids" not in st.session_state:
    st.session_state.ia_ids = []
if "cat_rapida" not in st.session_state:
    st.session_state.cat_rapida = "Todos"

st.markdown(f'{logo_bg_watermark}<div class="top-announce">BIENVENIDOS A TIENDA VENUS • RETIRO GRATIS EN IRARRÁZAVAL 651, LOCAL J</div>', unsafe_allow_html=True)

marcas_items = (
    '<div class="b-item"><div style="font-family:\'Cinzel Decorative\',serif;font-size:38px;font-weight:900;letter-spacing:3px;">Lattafa</div><svg width="46" height="24" viewBox="0 0 42 22"><path d="M4 18 L10 6 L21 13 L32 6 L38 18 Z" fill="none" stroke="#E6007E" stroke-width="2.5"/><circle cx="21" cy="4" r="2.5" fill="#FF47A3"/></svg></div>'
    '<div class="b-item"><div style="font-family:\'Orbitron\',sans-serif;font-size:36px;font-weight:900;letter-spacing:6px;">RIFFS</div><svg width="46" height="24" viewBox="0 0 42 22"><polygon points="21,2 34,11 21,20 8,11" fill="none" stroke="#E6007E" stroke-width="2.5"/><polygon points="21,6 28,11 21,16 14,11" fill="#FF47A3"/></svg></div>'
    '<div class="b-item"><div style="font-family:\'Playfair Display SC\',serif;font-size:38px;font-weight:900;letter-spacing:5px;">RASASI</div><svg width="46" height="24" viewBox="0 0 42 22"><circle cx="21" cy="11" r="8" fill="none" stroke="#E6007E" stroke-width="2.5"/><path d="M15 11 L21 5 L27 11 L21 17 Z" fill="#FF47A3"/></svg></div>'
    '<div class="b-item"><div style="font-family:\'Oswald\',sans-serif;font-size:40px;font-weight:700;letter-spacing:7px;">ARMAF</div><svg width="46" height="24" viewBox="0 0 42 22"><path d="M11 3 H31 V12 C31 17 21 20 21 20 C21 20 11 17 11 12 Z" fill="none" stroke="#E6007E" stroke-width="2.5"/><circle cx="21" cy="11" r="3" fill="#FF47A3"/></svg></div>'
    '<div class="b-item"><div style="font-family:\'Josefin Sans\',sans-serif;font-size:38px;font-weight:700;letter-spacing:8px;">AFNAN</div><svg width="46" height="24" viewBox="0 0 42 22"><polygon points="21,2 24,9 32,9 26,13 28,20 21,16 14,20 16,13 10,9 18,9" fill="none" stroke="#E6007E" stroke-width="2.2"/></svg></div>'
    '<div class="b-item"><div style="font-family:\'Cormorant Garamond\',serif;font-size:36px;font-weight:700;letter-spacing:4px;">MAISON ALHAMBRA</div><svg width="46" height="24" viewBox="0 0 42 22"><path d="M10 19 V10 C10 4 32 4 32 10 V19" fill="none" stroke="#E6007E" stroke-width="2.5"/><circle cx="21" cy="12" r="2.5" fill="#FF47A3"/></svg></div>'
    '<div class="b-item"><div style="font-family:\'Cinzel\',serif;font-size:36px;font-weight:800;letter-spacing:5px;">AL HARAMAIN</div><svg width="46" height="24" viewBox="0 0 42 22"><polygon points="21,3 35,19 7,19" fill="none" stroke="#E6007E" stroke-width="2.5"/><circle cx="21" cy="14" r="2.5" fill="#FF47A3"/></svg></div>'
)

html_banner = f"""
<link href="https://googleapis.com" rel="stylesheet">
<style>
*{{box-sizing:border-box;margin:0;padding:0;}}
@keyframes logoPulse{{0%,100%{{transform:scale(1);box-shadow:0 0 36px #E6007E;}}50%{{transform:scale(1.07);box-shadow:0 0 68px #FF1E90;}}}}
@keyframes marq{{0%{{transform:translateX(0);}}100%{{transform:translateX(-50%);}}}}
.box{{position:relative;width:100%;height:420px;border-radius:26px;overflow:hidden;border:4px solid #E6007E;background:#0A0A0A;margin-bottom:14px;}}
.sl{{position:absolute;inset:0;display:flex;align-items:center;justify-content:space-around;padding:20px;opacity:0;transform:translateX(40px);transition:all 0.7s ease;font-family:'Montserrat',sans-serif;}}
.sl.on{{opacity:1;transform:translateX(0);}}
.t1{{font-size:54px;font-weight:900;letter-spacing:8px;color:#FFF;}}
.t2{{color:#FF47A3;font-size:17px;font-weight:900;letter-spacing:3px;margin-top:8px;}}
.pill{{display:inline-block;background:#E6007E;color:#FFF;font-size:22px;font-weight:900;padding:12px 30px;border-radius:99px;margin-top:16px;border:2.5px solid #FFF;}}
.grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:14px;font-family:'Montserrat',sans-serif;}}
.card{{background:#0A0A0A;border:2px solid #222;border-bottom:5px solid #E6007E;border-radius:14px;padding:15px 8px;text-align:center;}}
.ct{{color:#FFF;font-size:14px;font-weight:900;margin-bottom:4px;}}
.cs{{color:#FF47A3;font-size:12px;font-weight:800;}}
.bar{{background:#0A0A0A;border-top:5px solid #E6007E;border-bottom:5px solid #E6007E;border-radius:16px;padding:26px 0;overflow:hidden;white-space:nowrap;box-shadow:0 10px 30px rgba(230,0,126,0.28);}}
.trk{{display:inline-flex;align-items:center;gap:68px;animation:marq 18s linear infinite;color:#FFF;}}
.b-item{{display:inline-flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;}}
</style>
<div class="box">
  <div class="sl on" style="background:radial-gradient(circle at 20% 50%,#3B0020,#0A0A0A 70%);"><div>{logo_slider_img}</div><div style="text-align:center;"><div class="t1">TIENDA VENUS</div><div class="t2">ALTA PERFUMERÍA ÁRABE • MUJER • HOMBRE • UNISEX</div><div class="pill">FRAGANCIAS DESDE $19.990 CLP</div></div></div>
  <div class="sl" style="background:radial-gradient(circle at 80% 50%,#2E0019,#0A0A0A 70%);"><div style="text-align:center;"><div class="t1">TIENDA VENUS</div><div class="t2">RETIRO EN TIENDA TOTALMENTE GRATIS</div><div class="pill">IRARRÁZAVAL 651, LOCAL J</div></div><div>{logo_slider_img}</div></div>
  <div class="sl" style="background:radial-gradient(circle at 50% 50%,#450026,#0A0A0A 75%);"><div>{logo_slider_img}</div><div style="text-align:center;"><div class="t1">TIENDA VENUS</div><div class="t2">LATTAFA • RIFFS • RASASI • ARMAF • AFNAN • AL HARAMAIN</div><div class="pill">PRODUCTOS 100% ORIGINALES Y SELLADOS</div></div></div>
</div>
<div class="grid">
  <div class="card"><div class="ct">RETIRO EN TIENDA GRATIS</div><div class="cs">IRARRÁZAVAL 651, LOCAL J</div></div>
  <div class="card"><div class="ct">PRODUCTOS 100% ORIGINALES</div><div class="cs">PERFUMERÍA ÁRABE AUTÉNTICA</div></div>
  <div class="card"><div class="ct">ALTA FIJACIÓN Y ESTELA</div><div class="cs">FRAGANCIAS DE LARGA DURACIÓN</div></div>
  <div class="card"><div class="ct">ASESORÍA PERSONALIZADA</div><div class="cs">ENCUENTRA TU AROMA IDEAL</div></div>
</div>
<div class="bar"><div class="trk">{marcas_items}{marcas_items}</div></div>
<script>
let i=0;const s=document.querySelectorAll('.sl');
setInterval(()=>{{s[i].classList.remove('on');i=(i+1)%s.length;s[i].classList.add('on');}},3400);
</script>
"""
components.html(html_banner, height=645)

col_vitrina, col_asesor = st.columns([2.4, 1.1])

with col_vitrina:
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

    col_busq, col_aro = st.columns([2.2, 1])
    with col_busq:
        busqueda = st.text_input("BUSCAR PERFUME POR NOMBRE, MARCA O NOTAS", placeholder="Ej: Yara, Lattafa, Riffs, Hawas, vainilla...")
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

with col_asesor:
    st.markdown("""
    <div class="advisor-panel">
        <div class="advisor-header">
            <div class="chat-icon">💬</div>
            <div>
                <div class="advisor-title">ASESOR DE FRAGANCIAS IA</div>
                <div class="advisor-status">● EN LÍNEA • TIENDA VENUS</div>
            </div>
        </div>
        <div class="chat-bubble">
            HOLA, SOY TU ASESOR PERSONAL. DIME QUÉ TIPO DE AROMA BUSCAS (DULCE, FRESCO, INTENSO, PARA REGALO O USO DIARIO) Y TE MUESTRO AL INSTANTE LOS PERFUMES IDEALES DE NUESTRO LOCAL.
        </div>
    </div>
    """, unsafe_allow_html=True)

    consulta_ia = st.text_input("ESCRIBE TU CONSULTA AQUÍ", placeholder="Ej: Busco un perfume dulce de mujer...", key="input_chat_asesor")
    if st.button("ENVIAR MENSAJE AL ASESOR", use_container_width=True):
        if consulta_ia.strip():
            with st.spinner("Buscando tus fragancias..."):
                resumen_stock = "\n".join([f"- ID:{p['id']} | {p['nombre']} ({p['marca']}) | Género: {p['genero']} | Aroma: {p['aroma']} | Precio: ${p['precio']:,} CLP | Notas: {p['notas']}" for p in catalogo])
                prompt = f"Eres el asesor experto en perfumería árabe de TIENDA VENUS en Chile (ubicada en Irarrázaval 651, Local J, con retiro en tienda gratis y productos 100% originales). Recomienda 1 o 2 opciones exactas de nuestro inventario disponible según lo que pide el cliente. Responde corto, cercano y menciona los precios en CLP. OBLIGATORIO: Al final del todo de tu respuesta, escribe exactamente una línea con los IDs recomendados en este formato: IDS_RECOMENDADOS: [1, 2]\n\nInventario disponible:\n{resumen_stock}\n\nConsulta del cliente: {consulta_ia}"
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
                    st.warning("Asesor ocupado en este momento.")

    if st.session_state.ia_texto:
        st.markdown(f'<div class="chat-bubble" style="border-left-color:#FF1E90;margin-top:10px;">{st.session_state.ia_texto}</div>', unsafe_allow_html=True)
        recomendados = [p for p in catalogo if p["id"] in st.session_state.ia_ids]
        for i, perf_rec in enumerate(recomendados):
            mostrar_tarjeta_perfume(perf_rec, f"ia_side_{i}")

with st.sidebar:
    if logo_b64:
        st.markdown(f'<div style="text-align:center;margin-bottom:12px;"><img src="data:image/png;base64,{logo_b64}" style="width:200px;height:200px;border-radius:50%;border:4px solid #E6007E;box-shadow:0 0 36px rgba(230,0,126,0.85);" /></div>', unsafe_allow_html=True)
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
logo_footer = f'<img src="data:image/png;base64,{logo_b64}" style="width:150px;height:150px;border-radius:50%;border:4px solid #E6007E;box-shadow:0 0 32px rgba(230,0,126,0.7);margin-bottom:12px;" /><br>' if logo_b64 else ""
st.markdown(f"<div style='text-align:center;'>{logo_footer}<p style='color:#0A0A0A;font-size:0.98rem;font-weight:900;letter-spacing:0.18em;'>TIENDA VENUS • IRARRÁZAVAL 651, LOCAL J • FRAGANCIAS ÁRABES 100% ORIGINALES</p></div>", unsafe_allow_html=True)
