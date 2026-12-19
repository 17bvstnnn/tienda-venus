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

st.set_page_config(
    page_title="TIENDA VENUS",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

components.html("""
<script>
const parentDoc = window.parent.document;

if (!parentDoc.getElementById('gold-particles')) {
    const canvas = parentDoc.createElement('canvas');
    canvas.id = 'gold-particles';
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
    window.parent.addEventListener('resize', () => {
        w = canvas.width = window.parent.innerWidth;
        h = canvas.height = window.parent.innerHeight;
    });

    const particles = Array.from({length: 55}, () => ({
        x: Math.random() * w,
        y: Math.random() * h,
        r: Math.random() * 2.2 + 0.6,
        vx: (Math.random() - 0.5) * 0.35,
        vy: -(Math.random() * 0.55 + 0.15),
        alpha: Math.random() * 0.65 + 0.2
    }));

    function draw() {
        ctx.clearRect(0, 0, w, h);
        for (let p of particles) {
            ctx.beginPath();
            ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
            ctx.fillStyle = `rgba(212, 175, 55, ${p.alpha})`;
            ctx.shadowBlur = 8;
            ctx.shadowColor = '#FCF6BA';
            ctx.fill();
            p.x += p.vx;
            p.y += p.vy;
            if (p.y < -10) { p.y = h + 10; p.x = Math.random() * w; }
            if (p.x < -10) p.x = w + 10;
            if (p.x > w + 10) p.x = -10;
        }
        requestAnimationFrame(draw);
    }
    draw();
}

setInterval(() => {
    const cards = parentDoc.querySelectorAll('.perfume-card');
    cards.forEach(card => {
        if (card.dataset.tiltBound) return;
        card.dataset.tiltBound = 'true';
        card.addEventListener('mousemove', (e) => {
            const rect = card.getBoundingClientRect();
            const x = (e.clientX - rect.left) / rect.width - 0.5;
            const y = (e.clientY - rect.top) / rect.height - 0.5;
            card.style.transform = `perspective(700px) rotateY(${x * 12}deg) rotateX(${-y * 12}deg) translateY(-6px)`;
        });
        card.addEventListener('mouseleave', () => {
            card.style.transform = 'perspective(700px) rotateY(0deg) rotateX(0deg) translateY(0px)';
        });
    });
}, 800);
</script>
""", height=0)

st.markdown("""
<style>
@import url('https://googleapis.com');

@keyframes goldShimmer {
    0% { background-position: -200% center; }
    100% { background-position: 200% center; }
}

@keyframes marqueeScroll {
    0% { transform: translateX(0%); }
    100% { transform: translateX(-50%); }
}

@keyframes floatSlow {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-5px); }
}

@keyframes pulseGlow {
    0%, 100% { box-shadow: 0 10px 35px rgba(0,0,0,0.85), 0 0 15px rgba(212,175,55,0.2); }
    50% { box-shadow: 0 14px 45px rgba(0,0,0,0.95), 0 0 32px rgba(212,175,55,0.48); }
}

.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
    background: radial-gradient(circle at 50% 0%, #19150D 0%, #090B10 60%, #050609 100%) !important;
    color: #F5F5F5 !important;
    font-family: 'Plus Jakarta Sans', sans-serif;
}

[data-testid="stSidebar"] {
    background-color: #0D1018 !important;
    border-right: 1px solid rgba(212, 175, 55, 0.28);
}

.hero-banner {
    position: relative;
    z-index: 1;
    background: linear-gradient(145deg, rgba(34, 29, 18, 0.88) 0%, rgba(11, 13, 18, 0.96) 100%);
    border: 1px solid rgba(212, 175, 55, 0.55);
    border-radius: 22px;
    padding: 2.1rem 1rem 1.4rem 1rem;
    text-align: center;
    margin-bottom: 1.5rem;
    animation: pulseGlow 4s infinite ease-in-out;
    overflow: hidden;
}

.hero-title {
    font-family: 'Cinzel', serif !important;
    font-size: clamp(2.2rem, 5.5vw, 3.7rem);
    font-weight: 800;
    letter-spacing: 0.22em;
    background: linear-gradient(90deg, #AA771C 0%, #FCF6BA 25%, #D4AF37 50%, #FCF6BA 75%, #AA771C);
    background-size: 200% auto;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: goldShimmer 4.5s linear infinite;
    margin: 0 0 14px 0;
}

.marquee-wrap {
    width: 100%;
    overflow: hidden;
    border-top: 1px solid rgba(212, 175, 55, 0.25);
    padding-top: 10px;
    white-space: nowrap;
}

.marquee-track {
    display: inline-block;
    animation: marqueeScroll 18s linear infinite;
    color: #E6C775;
    font-size: 0.78rem;
    letter-spacing: 0.2em;
    font-weight: 600;
}

.perfume-card {
    position: relative;
    z-index: 1;
    background: linear-gradient(160deg, rgba(22, 27, 40, 0.92) 0%, rgba(12, 15, 24, 0.98) 100%);
    border: 1px solid rgba(212, 175, 55, 0.3);
    border-radius: 18px;
    padding: 15px;
    margin-bottom: 14px;
    transition: transform 0.15s ease-out, border-color 0.3s ease, box-shadow 0.3s ease;
    transform-style: preserve-3d;
}

.perfume-card:hover {
    border-color: rgba(252, 246, 186, 0.9);
    box-shadow: 0 18px 40px rgba(0, 0, 0, 0.8), 0 0 26px rgba(212, 175, 55, 0.32);
}

.perfume-card img {
    border-radius: 12px !important;
    animation: floatSlow 5s ease-in-out infinite;
}

.badge-genero {
    display: inline-block;
    background: rgba(212, 175, 55, 0.18);
    color: #F3D98B;
    border: 1px solid rgba(212, 175, 55, 0.5);
    padding: 3px 11px;
    border-radius: 999px;
    font-size: 0.74rem;
    font-weight: 600;
    margin-bottom: 6px;
}

.badge-aroma {
    display: inline-block;
    background: rgba(255, 255, 255, 0.08);
    color: #CBD5E1;
    padding: 3px 11px;
    border-radius: 999px;
    font-size: 0.74rem;
    margin-left: 5px;
    margin-bottom: 6px;
}

.marca-txt {
    color: #D4AF37;
    font-size: 0.76rem;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    margin-top: 6px;
}

.nombre-txt {
    color: #FFFFFF;
    font-size: 1.18rem;
    font-weight: 700;
    margin: 2px 0 6px 0;
}

.notas-txt {
    color: #94A3B8;
    font-size: 0.85rem;
    line-height: 1.45;
    min-height: 44px;
}

.precio-txt {
    font-size: 1.42rem;
    font-weight: 800;
    color: #FCF6BA;
    margin: 10px 0 10px 0;
    text-shadow: 0 0 14px rgba(212, 175, 55, 0.35);
}

div.stButton > button {
    background: linear-gradient(90deg, #AA771C, #FCF6BA, #D4AF37) !important;
    background-size: 200% auto !important;
    color: #0B0D12 !important;
    font-weight: 800 !important;
    border: none !important;
    border-radius: 11px !important;
    transition: all 0.25s ease !important;
    box-shadow: 0 4px 16px rgba(212, 175, 55, 0.3) !important;
}

div.stButton > button:hover {
    background-position: right center !important;
    transform: scale(1.03) !important;
    box-shadow: 0 8px 25px rgba(212, 175, 55, 0.6) !important;
}

div.stButton > button p, div.stButton > button span {
    color: #0B0D12 !important;
    font-weight: 800 !important;
}
</style>
""", unsafe_allow_html=True)

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
ARCHIVO_CATALOGO = "catalogo_venus.json"
WHATSAPP_TIENDA = "569" + "37385138"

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

def obtener_logo_b64():
    for nombre_arch in ["logo.png", "logo.jpg", "logo.jpeg", "logo.webp"]:
        if os.path.exists(nombre_arch):
            with open(nombre_arch, "rb") as f:
                return base64.b64encode(f.read()).decode("utf-8")
    return ""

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

def mostrar_tarjeta_perfume(perfume, key_prefix):
    st.markdown('<div class="perfume-card">', unsafe_allow_html=True)
    if perfume["imagen"].startswith("data:image") or "pexels.com" in perfume["imagen"] or perfume["imagen"].endswith((".jpg", ".jpeg", ".png", ".webp")):
        st.image(perfume["imagen"], use_container_width=True)
    else:
        st.markdown('<div style="height:170px;display:flex;align-items:center;justify-content:center;background:#1A2030;border-radius:12px;font-size:3rem;">🧴</div>', unsafe_allow_html=True)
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

    if st.button("🛒 Agregar al pedido", key=f"{key_prefix}_{perfume['id']}", use_container_width=True):
        st.session_state.carrito.append(perfume)
        st.toast(f"✅ {perfume['nombre']} agregado a tu pedido")
    st.markdown('</div>', unsafe_allow_html=True)

logo_b64 = obtener_logo_b64()
logo_html_hero = f'<img src="data:image/png;base64,{logo_b64}" style="width:96px;height:96px;border-radius:50%;border:2px solid #D4AF37;box-shadow:0 0 28px rgba(212,175,55,0.6);margin-bottom:12px;animation:floatSlow 4s ease-in-out infinite;" />' if logo_b64 else ""
logo_html_bg = f'<img src="data:image/png;base64,{logo_b64}" style="position:fixed;top:52%;left:55%;transform:translate(-50%,-50%);width:430px;opacity:0.06;pointer-events:none;z-index:0;mix-blend-mode:lighten;" />' if logo_b64 else ""

catalogo = cargar_catalogo()
if "carrito" not in st.session_state:
    st.session_state.carrito = []
if "ia_texto" not in st.session_state:
    st.session_state.ia_texto = ""
if "ia_ids" not in st.session_state:
    st.session_state.ia_ids = []

st.markdown(f"""
{logo_html_bg}
<div class="hero-banner">
    {logo_html_hero}
    <h1 class="hero-title">TIENDA VENUS</h1>
    <div class="marquee-wrap">
        <div class="marquee-track">
            ✦ FRAGANCIAS ÁRABES ORIGINALES &nbsp;&nbsp;•&nbsp;&nbsp; MUJER • HOMBRE • UNISEX &nbsp;&nbsp;•&nbsp;&nbsp; ALTA FIJACIÓN &nbsp;&nbsp;•&nbsp;&nbsp; ENVÍOS A TODO CHILE &nbsp;&nbsp;•&nbsp;&nbsp;
            ✦ FRAGANCIAS ÁRABES ORIGINALES &nbsp;&nbsp;•&nbsp;&nbsp; MUJER • HOMBRE • UNISEX &nbsp;&nbsp;•&nbsp;&nbsp; ALTA FIJACIÓN &nbsp;&nbsp;•&nbsp;&nbsp; ENVÍOS A TODO CHILE &nbsp;&nbsp;•&nbsp;&nbsp;
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

with st.expander("🤖 Asesor de Fragancias IA — ¿No sabes cuál elegir? Cuéntame qué estilo buscas", expanded=True):
    consulta_ia = st.text_input("Ej: Busco un perfume de mujer dulce que dure todo el día, o uno de hombre fresco para verano...")
    if st.button("✨ Pedir recomendación", use_container_width=True):
        if consulta_ia.strip():
            with st.spinner("Analizando nuestras fragancias disponibles..."):
                resumen_stock = "\n".join([
                    f"- ID:{p['id']} | {p['nombre']} ({p['marca']}) | Género: {p['genero']} | Aroma: {p['aroma']} | Precio: ${p['precio']:,} CLP | Notas: {p['notas']}"
                    for p in catalogo
                ])
                prompt = f"""
Eres el asesor experto en perfumería árabe de TIENDA VENUS en Chile.
Recomienda 2 o 3 opciones exactas de nuestro inventario disponible según lo que pide el cliente.
Responde corto, elegante y menciona los precios en CLP.
OBLIGATORIO: Al final del todo de tu respuesta, escribe exactamente una línea con los IDs recomendados en este formato: IDS_RECOMENDADOS: [1, 2]

Inventario disponible:
{resumen_stock}

Consulta del cliente: {consulta_ia}
"""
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
            st.markdown("#### ✨ Fragancias recomendadas para ti (agrégalas directo aquí):")
            cols_ia = st.columns(len(recomendados))
            for i, perf_rec in enumerate(recomendados):
                with cols_ia[i]:
                    mostrar_tarjeta_perfume(perf_rec, f"ia_rec_{i}")

col_busq, col_gen, col_aro = st.columns([2, 1, 1])
with col_busq:
    busqueda = st.text_input("🔍 Buscar por nombre, marca o notas...", placeholder="Ej: Yara, Lattafa, Hawas, vainilla...")
with col_gen:
    filtro_genero = st.selectbox("👤 Género", ["Todos", "Mujer", "Hombre", "Unisex"])
with col_aro:
    filtro_aroma = st.selectbox("🌿 Estilo de Aroma", ["Todos", "Dulce / Vainilla", "Floral / Frutal", "Fresco / Cítrico", "Intenso / Amaderado"])

perfumes_filtrados = [
    p for p in catalogo
    if (busqueda.lower() in p["nombre"].lower() or busqueda.lower() in p["marca"].lower() or busqueda.lower() in p["notas"].lower())
    and (filtro_genero == "Todos" or p["genero"] == filtro_genero)
    and (filtro_aroma == "Todos" or p["aroma"] == filtro_aroma)
]

st.write("")
if not perfumes_filtrados:
    st.warning("No encontramos fragancias con ese filtro. Prueba seleccionando 'Todos'.")
else:
    cols = st.columns(3)
    for idx, perfume in enumerate(perfumes_filtrados):
        with cols[idx % 3]:
            mostrar_tarjeta_perfume(perfume, f"cat_{idx}")

with st.sidebar:
    if logo_b64:
        st.markdown(f'<div style="text-align:center;margin-bottom:8px;"><img src="data:image/png;base64,{logo_b64}" style="width:72px;height:72px;border-radius:50%;border:1.5px solid #D4AF37;box-shadow:0 0 15px rgba(212,175,55,0.4);" /></div>', unsafe_allow_html=True)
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
st.markdown("<p style='text-align:center;color:#94A3B8;font-size:0.85rem;'>✨ TIENDA VENUS • Fragancias Árabes Exclusivas</p>", unsafe_allow_html=True)
