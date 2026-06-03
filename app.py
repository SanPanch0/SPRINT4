import streamlit as st
import os
import re
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="KraftPack Per\u00fa - Asistente Comercial",
    page_icon="\U0001f4e6",
    layout="wide",
)

API_KEY = os.getenv("GROQ_API_KEY")
if not API_KEY or API_KEY == "placeholder":
    st.error("\u26a0\ufe0f GROQ_API_KEY no configurada. Crea un archivo .env con GROQ_API_KEY=tu_api_key")
    st.stop()

from langchain_groq import ChatGroq

llm = ChatGroq(model="llama3-8b-8192", api_key=API_KEY)

from memory.session_memory import SessionMemory
from tools.catalogo_tool import consultar_catalogo, consultar_servicios, buscar_producto

session = SessionMemory()

BRWN = "#8B5E3C"
GRN = "#5C6B2E"
BRWN_LIGHT = "#F5EDE6"
GRN_LIGHT = "#EEF2E6"

st.markdown(f"""
<style>
    .block-container {{ padding-top: 1.5rem !important; }}
    .kraft-header {{
        background: linear-gradient(135deg, {BRWN} 0%, #A0714E 100%);
        padding: 1.2rem 2rem; border-radius: 12px; margin-bottom: 1rem;
        box-shadow: 0 2px 8px rgba(139,94,60,0.25);
    }}
    .kraft-header h1 {{ color: #fff; margin:0; font-size: 1.8rem; font-weight: 700; letter-spacing: -0.5px; }}
    .kraft-header p {{ color: rgba(255,255,255,0.9); margin:4px 0 0 0; font-size:0.95rem; }}
    .sprint-badge {{
        display: inline-block; padding: 4px 14px; border-radius: 20px;
        font-size: 0.85rem; font-weight: 600;
    }}
    .badge-s3 {{ background: {BRWN_LIGHT}; color: {BRWN}; border: 1px solid {BRWN}; }}
    .badge-s4 {{ background: {GRN_LIGHT}; color: {GRN}; border: 1px solid {GRN}; }}

    .agent-chip {{
        display: inline-block; padding: 2px 12px; border-radius: 14px;
        color: #fff; font-size: 0.78rem; font-weight: 500; margin-right: 4px;
    }}
    .chip-catalogo {{ background: {BRWN}; }}
    .chip-cotizador {{ background: {GRN}; }}
    .chip-recomendador {{ background: #2E6B5C; }}
    .chip-supervisor {{ background: #5A5A5A; }}
    .contact-bar {{
        background: {GRN_LIGHT}; padding: 0.7rem 1.2rem; border-radius: 8px;
        margin-top: 1rem; font-size:0.85rem; color: #1a1a1a;
    }}
    .contact-bar strong {{ color:#1a1a1a; }}
    .contact-bar a {{ color: {BRWN}; text-decoration: none; font-weight: 500; }}
    .contact-bar a:hover {{ text-decoration: underline; }}
    hr {{ margin: 0.6rem 0; border-color: #E8DDD4; }}
    .stSidebar .sidebar-content {{ background: #FAF7F4; }}
    .sidebar-contact {{ font-size:0.82rem; line-height:1.5; color:#1a1a1a; }}
    .sidebar-contact a {{ color:{BRWN}; }}

    [data-testid="stChatMessageContent"] {{
        background-color: #FDF6EC !important;
        border-left: 4px solid {BRWN} !important;
        border-radius: 8px !important;
        padding: 0.9rem 1.1rem !important;
        color: #1a1a1a !important;
    }}
    [data-testid="stChatMessageContent"] p {{
        color: #1a1a1a !important;
    }}
    [data-testid="stChatMessageContent"] strong {{
        color: #1a1a1a !important;
    }}
    [data-testid="stChatMessageContent"] em {{
        color: #1a1a1a !important;
    }}
    [data-testid="stChatMessageContent"] li {{
        color: #1a1a1a !important;
    }}
    div[data-testid="stChatMessage"]:has(div[data-testid="stChatMessageAvatar"] svg) + div div[data-testid="stChatMessageContent"] {{
        background-color: transparent !important;
        border-left: none !important;
        padding: 0 !important;
    }}
    .st-emotion-cache-1c7y2kd {{ background: transparent !important; }}
</style>
""", unsafe_allow_html=True)


# ── helpers ──────────────────────────────────────────────

def render_styled_header(sprint_label, sprint_type):
    badge_class = "badge-s3" if "3" in sprint_label else "badge-s4"
    st.markdown(f"""
    <div class="kraft-header">
        <h1>\U0001f4e6 KraftPack Per\u00fa</h1>
        <p>Asistente Inteligente Comercial &bull; <span class="sprint-badge {badge_class}">{sprint_label}</span></p>
    </div>
    """, unsafe_allow_html=True)
    subtitle = (
        "<em>Metodolog\u00eda CRISP-ML + Scrum &mdash; Razonamiento y Herramientas</em>"
        if sprint_type == "s3" else
        "<em>Agente Supervisor + Workers especializados con LangGraph</em>"
    )
    st.markdown(f"<p style='color:#666;font-size:0.9rem;margin-top:-6px;'>{subtitle}</p>", unsafe_allow_html=True)


def render_sidebar():
    with st.sidebar:
        st.markdown(
            f"<h3 style='color:{BRWN};margin-bottom:0;'>KraftPack</h3>"
            f"<p style='color:#888;font-size:0.8rem;margin-top:0;'>Per\u00fa</p>",
            unsafe_allow_html=True,
        )
        st.markdown("---")
        sprint_option = st.radio(
            "Sprint",
            ["Sprint 3 - Razonamiento y Herramientas", "Sprint 4 - Arquitectura Multi-Agente"],
            label_visibility="collapsed",
        )
        st.markdown("---")
        dash = "\u2014"
        with st.expander("\U0001f9e0 Memoria de Sesi\u00f3n", expanded=False):
            for k, emoji, label in [("producto","\U0001f4e6","Producto"),("cantidad","#\ufe0f\u20e3","Cantidad"),("tipo_negocio","\U0001f3ed","Negocio")]:
                v = session.get(k)
                st.markdown(f"**{emoji} {label}:** {v or dash}", unsafe_allow_html=True)
        st.markdown("---")
        st.markdown(
            f"<div class='sidebar-contact'>"
            f"\U0001f4e7 <a href='mailto:info@kraftpackperu.com' style='color:{BRWN}'>info@kraftpackperu.com</a><br>"
            f"\U0001f4de <strong>+51 936212151</strong><br>"
            f"\U0001f4cd Cusco, Per\u00fa"
            f"</div>",
            unsafe_allow_html=True,
        )
        st.markdown(
            f"<p style='color:#aaa;font-size:0.7rem;margin-top:1rem;'>"
            f"\U0001f4a1 Consulta sobre bolsas Doypack, Dual Kraft, Bilaminadas, empaques de caf\u00e9 y servicios de personalizaci\u00f3n.</p>",
            unsafe_allow_html=True,
        )
    return sprint_option


def render_product_cards(productos):
    for i in range(0, len(productos), 2):
        row = productos[i:i+2]
        cols = st.columns(2)
        for j, prod in enumerate(row):
            with cols[j]:
                is_svc = prod.get("tipo") == "servicio"
                emoji = prod.get("emoji", "\U0001f4e6")
                disp = prod["disponible"]
                badge_color = "#2E7D32" if disp else "#C62828"
                badge_bg = "#E8F5E9" if disp else "#FFEBEE"
                badge_text = "\u2705 Disponible" if disp else "\u274c Agotado"

                img_html = ""
                if not is_svc and "imagen_url" in prod:
                    img_html = f'<img src="{prod["imagen_url"]}" style="width:100%;height:140px;object-fit:cover;display:block;">'

                price_html = ""
                if not is_svc:
                    price_html = f"""
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-top:8px;">
                        <span style="color:{GRN};font-weight:700;font-size:1.05rem;">S/ {prod['precio_unitario']:.2f} / {prod['unidad']}</span>
                        <span style="background:{badge_bg};color:{badge_color};padding:2px 10px;border-radius:12px;font-size:0.72rem;font-weight:600;">{badge_text}</span>
                    </div>"""
                else:
                    price_html = f"""
                    <div style="margin-top:8px;">
                        <span style="background:{badge_bg};color:{badge_color};padding:2px 10px;border-radius:12px;font-size:0.72rem;font-weight:600;">{badge_text}</span>
                    </div>"""

                st.markdown(f"""
                <div style="border:1px solid #E8DDD4;border-radius:12px;overflow:hidden;background:#FDF6EC;margin-bottom:1rem;box-shadow:0 2px 8px rgba(0,0,0,0.04);transition:box-shadow 0.2s;color:#1a1a1a;">
                    {img_html}
                    <div style="padding:0.8rem 1rem 1rem;color:#1a1a1a;">
                        <div style="font-size:1.1rem;margin-bottom:4px;color:#1a1a1a;">
                            {emoji} <strong style="color:{BRWN};">{prod['nombre']}</strong>
                        </div>
                        <p style="color:#1a1a1a;font-size:0.83rem;margin:0 0 4px 0;line-height:1.4;">{prod['descripcion']}</p>
                        {price_html}
                        <div style="border-top:1px solid #E8DDD4;margin-top:8px;padding-top:6px;font-size:0.75rem;color:#1a1a1a;">
                            {emoji} Categor\u00eda: {prod.get('categoria','general').replace('_',' ').title()}
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)


def detect_products_from_query(query):
    q = query.lower()
    results = None
    if any(p in q for p in ["doypack", "ventana", "zip", "cierre", "superfoods", "suplementos"]):
        results = buscar_producto("doypack")
    elif "dual" in q:
        results = buscar_producto("dual kraft")
    elif any(p in q for p in ["bilaminada", "transparente mate", "granel", "semillas", "frutos secos"]):
        results = buscar_producto("bilaminada")
    elif any(p in q for p in ["caf\u00e9", "cafe", "250g", "500g", "trilaminado"]):
        results = buscar_producto("caf\u00e9")
    elif any(p in q for p in ["asesor", "personaliz", "impresi", "serigrafiado", "logo", "env\u00edo", "envio", "mayor", "menor", "servicio", "contacto"]):
        results = consultar_servicios()
    elif any(p in q for p in ["todos", "cat\u00e1logo", "catalogo", "productos disponibles", "listado", "muestra"]):
        results = consultar_catalogo()
    return results


def agent_chip(agent_name):
    chip_map = {
        "Worker Catalogo": ("chip-catalogo", "\U0001f4cb"),
        "Worker Cotizador": ("chip-cotizador", "\U0001f4b0"),
        "Worker Recomendador": ("chip-recomendador", "\U0001f3af"),
    }
    cls, ico = chip_map.get(agent_name, ("chip-supervisor", "\U0001f916"))
    return f"<span class='agent-chip {cls}'>{ico} {agent_name.replace('Worker ', '')}</span>"


def contact_line():
    return (
        "<div class='contact-bar'>"
        "\U0001f4e7 <a href='mailto:info@kraftpackperu.com'>info@kraftpackperu.com</a>"
        " \u00a0|\u00a0 \U0001f4de <strong>+51 936212151</strong>"
        " \u00a0|\u00a0 \U0001f4cd Cusco, Per\u00fa"
        "</div>"
    )


REJECT_KEYWORDS = [
    "clima", "lluvia", "temperatura", "clima",
    "pol\u00edtica", "politica", "presidente", "gobierno", "elecciones", "voto", "votar",
    "matem\u00e1ticas", "matematicas", "f\u00f3rmula", "formula", "ecuaci\u00f3n", "ecuacion",
    "deporte", "f\u00fatbol", "futbol", "partido", "campeonato",
    "m\u00fasica", "musica", "cantante", "canci\u00f3n", "cancion",
    "pel\u00edcula", "pelicula", "cine", "actor", "actriz",
    "receta de cocina", "cocinar",
    "virus", "enfermedad", "medicamento",
    "programaci\u00f3n", "programacion", "c\u00f3digo", "codigo", "bug", "software",
]

def is_packaging_query(query):
    q = query.lower().strip()
    for kw in REJECT_KEYWORDS:
        if kw in q:
            return False
    return True


sprint_option = render_sidebar()


# ══════════════════ SPRINT 3 ══════════════════════════════

def sprint_3_ui():
    render_styled_header("Sprint 3 \u2014 Razonamiento y Herramientas", "s3")

    if "messages_s3" not in st.session_state:
        st.session_state.messages_s3 = [
            {"role": "assistant", "content": (
                "\U0001f44b \u00a1Hola! Soy el asistente comercial de **KraftPack Per\u00fa**. "
                "Puedo ayudarte con informaci\u00f3n sobre:\n\n"
                "\U0001f4e6 **Bolsas Doypack** con ventana\n"
                "\U0001f4e6 **Bolsas Dual Kraft** (frente transparente + dorso kraft)\n"
                "\U0001f4e6 **Bolsas Bilaminadas Transparente Mate**\n"
                "\U0001f4e6 **Bolsas de Caf\u00e9** 250g y 500g (trilaminado 8 sellos)\n"
                "\U0001f527 Servicios de asesor\u00eda, personalizaci\u00f3n y env\u00edos\n\n"
                "\u00bfEn qu\u00e9 puedo ayudarte?"
            )}
        ]

    for msg in st.session_state.messages_s3:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("Ej: \u00bfQu\u00e9 productos tienen? o \u00bfCu\u00e1nto cuestan 500 bolsas Doypack?"):
        st.session_state.messages_s3.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        session.add_message("user", prompt)
        session.extract_context(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Pensando..."):
                if not is_packaging_query(prompt):
                    respuesta = (
                        "Lo siento, solo atiendo consultas sobre empaques de **KraftPack Per\u00fa**. "
                        "Puedes preguntarme por nuestros productos o servicios."
                    )
                else:
                    try:
                        resp = llm.invoke([
                            {"role": "system", "content": (
                                "Eres un asistente comercial de KraftPack Per\u00fa, empresa peruana de empaques. "
                                "Responde de manera formal, comercial y profesional. "
                                "Solo respondes sobre los productos reales: Bolsa Doypack con Ventana, "
                                "Bolsa Dual Kraft, Bolsa Bilaminada Transparente Mate, "
                                "Bolsa de Caf\u00e9 250g, Bolsa de Caf\u00e9 500g, y servicios "
                                "(asesor\u00eda, personalizaci\u00f3n, ventas). "
                                "Nunca inventes productos que no est\u00e9n en tu cat\u00e1logo. "
                                "Informaci\u00f3n de contacto: info@kraftpackperu.com, +51 936212151."
                            )},
                            {"role": "user", "content": prompt},
                        ])
                        respuesta = resp.content
                    except Exception:
                        intent = prompt.lower()
                        from agents.worker_catalogo import handle as cat_h
                        from agents.worker_cotizador import handle as cot_h
                        from agents.worker_recomendador import handle as rec_h
                        if any(w in intent for w in ["cotiz","precio","costo","presupuesto","vale"]):
                            respuesta = cot_h(prompt, session, llm)
                        elif any(w in intent for w in ["recomend","sugiere","sugerencia","ideal para","mejor para"]):
                            respuesta = rec_h(prompt, session, llm)
                        else:
                            respuesta = cat_h(prompt, session, llm)

                st.markdown(respuesta + "\n\n" + contact_line() if "info@kraftpackperu.com" not in respuesta else respuesta)

                productos = detect_products_from_query(prompt)
                if productos:
                    st.markdown("---")
                    st.markdown(f"<h4 style='color:{BRWN};margin:0.5rem 0;font-size:1.1rem;'>\U0001f4f0 Productos destacados</h4>", unsafe_allow_html=True)
                    render_product_cards(productos)

                session.add_message("assistant", respuesta)


# ══════════════════ SPRINT 4 ══════════════════════════════

def sprint_4_ui():
    render_styled_header("Sprint 4 \u2014 Arquitectura Multi-Agente", "s4")

    if "supervisor" not in st.session_state:
        from agents.supervisor import SupervisorAgent
        st.session_state.supervisor = SupervisorAgent(llm=llm)

    if "messages_s4" not in st.session_state:
        st.session_state.messages_s4 = [
            {"role": "assistant", "content": (
                "\U0001f44b \u00a1Hola! Soy el **sistema multi-agente** de KraftPack Per\u00fa.\n\n"
                "Tengo agentes especializados:\n"
                + agent_chip("Worker Catalogo") + " Cat\u00e1logo de productos\n"
                + agent_chip("Worker Cotizador") + " Cotizaciones con descuentos\n"
                + agent_chip("Worker Recomendador") + " Recomendaciones por negocio\n\n"
                "\u00bfEn qu\u00e9 puedo ayudarte?"
            )}
        ]

    for msg in st.session_state.messages_s4:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("Ej: \u00bfQu\u00e9 me recomiendas para mi cafeter\u00eda?"):
        st.session_state.messages_s4.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        session.add_message("user", prompt)
        session.extract_context(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Agentes trabajando..."):
                try:
                    supervisor = st.session_state.supervisor
                    respuesta, trace = supervisor.process(prompt, session)
                except Exception as e:
                    respuesta = f"Error en el sistema multi-agente: {str(e)}"
                    trace = [{"agente": "Sistema", "error": str(e)}]

                st.markdown(respuesta)

                worker_agents = [t for t in trace if t["agente"].startswith("Worker")]
                if worker_agents:
                    chips = "  ".join(agent_chip(t["agente"]) for t in worker_agents)
                    st.markdown(f"<div style='margin:6px 0 8px;color:#1a1a1a;'>\U0001f916 Agente activo: {chips}</div>", unsafe_allow_html=True)

                productos = detect_products_from_query(prompt)
                if productos:
                    st.markdown("---")
                    st.markdown(f"<h4 style='color:{BRWN};margin:0.5rem 0;'>\U0001f4f0 Productos destacados</h4>", unsafe_allow_html=True)
                    render_product_cards(productos)

                with st.expander("\U0001f50d Trazabilidad - Ver qu\u00e9 agente respondi\u00f3"):
                    for paso in trace:
                        a = paso.get("agente","?")
                        if "accion" in paso:
                            st.markdown(f"**<span style='color:#1a1a1a;'>{a}</span>:** <span style='color:#1a1a1a;'>_{paso['accion']}_</span>", unsafe_allow_html=True)
                        elif "respuesta" in paso:
                            st.markdown(f"**<span style='color:#1a1a1a;'>{a}</span>:** <span style='color:#1a1a1a;'>\u2705 respuesta generada</span>", unsafe_allow_html=True)
                        elif "error" in paso:
                            st.markdown(f"\u26a0\ufe0f **<span style='color:#1a1a1a;'>{a}</span>:** <span style='color:#1a1a1a;'>{paso['error']}</span>", unsafe_allow_html=True)

                if "info@kraftpackperu.com" not in respuesta:
                    st.markdown(contact_line(), unsafe_allow_html=True)

                session.add_message("assistant", respuesta)


# ══════════════════ MAIN ══════════════════════════════════

if sprint_option.startswith("Sprint 3"):
    sprint_3_ui()
else:
    sprint_4_ui()
