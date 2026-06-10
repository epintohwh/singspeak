"""
  STREAMLIT STARTER — SignSpeak Fase 2

Este es el esqueleto de la app web del proyecto.
En esta fase solo se construye la INTERFAZ (layout):
  - Título y descripción
  - Sidebar con controles
  - Área principal con placeholder para video
  - Área de resultados

NO integra la cámara aún — eso será en Fase 4.
Por ahora usamos placeholders y componentes estáticos.

Para ejecutar:
  streamlit run streamlit_starter.py

Requisitos:
  pip install streamlit

Estructura de la interfaz:
  ┌──────────────────────────────────────────────┐
  │              SignSpeak - Header              │
  ├────────┬─────────────────────────────────────┤
  │        │                                     │
  │  Side  │    Área de video (placeholder)      │
  │  bar   │                                     │
  │        ├─────────────────────────────────────┤
  │  Con-  │    Resultado de detección           │
  │  trols │                                     │
  │        ├─────────────────────────────────────┤
  │  Info  │    Texto traducido acumulado        │
  │        │                                     │
  └────────┴─────────────────────────────────────┘
"""

import streamlit as st

# CONFIGURACIÓN DE LA PÁGINA
st.set_page_config(
    page_title="SignSpeak — Traductor de Senas",
    page_icon="🤟",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ESTILOS CSS PERSONALIZADOS
st.markdown("""
<style>
    /* Título principal */
    .main-title {
        text-align: center;
        background: linear-gradient(135deg, #6C63FF, #00D9FF);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.8rem;
        font-weight: 800;
        margin-bottom: 0;
    }

    /* Subtítulo */
    .subtitle {
        text-align: center;
        color: #888;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }

    /* Caja de predicción */
    .prediction-box {
        background: linear-gradient(135deg, #6C63FF, #00D9FF);
        color: white;
        padding: 25px;
        border-radius: 15px;
        text-align: center;
        font-size: 4rem;
        font-weight: bold;
        margin: 10px 0;
        min-height: 100px;
        display: flex;
        align-items: center;
        justify-content: center;
    }

    .prediction-box.empty {
        opacity: 0.3;
    }

    /* Caja de texto traducido */
    .text-output {
        background: #1a1a2e;
        color: #eee;
        padding: 20px;
        border-radius: 10px;
        font-size: 1.5rem;
        font-family: 'Courier New', monospace;
        min-height: 60px;
        letter-spacing: 3px;
    }

    /* Tarjeta informativa */
    .info-card {
        background: #f0f2f6;
        padding: 15px 20px;
        border-radius: 10px;
        border-left: 4px solid #6C63FF;
        margin-bottom: 10px;
    }

    /* Placeholder de video */
    .video-placeholder {
        background: #0e1117;
        border: 2px dashed #333;
        border-radius: 12px;
        padding: 80px 20px;
        text-align: center;
        color: #555;
        font-size: 1.1rem;
    }

    /* Estado del sistema */
    .status-online {
        color: #00c853;
        font-weight: bold;
    }
    .status-offline {
        color: #ff5252;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# ESTADO DE LA SESIÓN
# Streamlit re-ejecuta todo el script cada vez que hay interacción.
# session_state permite mantener datos entre re-ejecuciones.
if "texto_acumulado" not in st.session_state:
    st.session_state.texto_acumulado = ""
if "camera_activa" not in st.session_state:
    st.session_state.camera_activa = False
if "historial" not in st.session_state:
    st.session_state.historial = []

# SIDEBAR — Controles y configuración
with st.sidebar:
    st.image("https://img.icons8.com/color/96/sign-language.png", width=60)
    st.title("SignSpeak")
    st.caption("Traductor de Lenguaje de Senas")

    st.divider()

    # --- Sección: Controles de cámara ---
    st.header("📷 Camara")

    # Botón de iniciar/detener
    col_start, col_stop = st.columns(2)
    with col_start:
        if st.button("▶️ Iniciar", use_container_width=True, type="primary"):
            st.session_state.camera_activa = True
            st.toast("Camara iniciada (simulacion)")
    with col_stop:
        if st.button("⏹️ Detener", use_container_width=True):
            st.session_state.camera_activa = False
            st.toast("Camara detenida")

    # Estado
    if st.session_state.camera_activa:
        st.markdown('<span class="status-online">● Camara activa</span>', unsafe_allow_html=True)
    else:
        st.markdown('<span class="status-offline">● Camara inactiva</span>', unsafe_allow_html=True)

    st.divider()

    # Sección: Configuración del modelo
    st.header("⚙️ Configuracion")

    confianza = st.slider(
        "Confianza minima",
        min_value=0.30,
        max_value=0.95,
        value=0.60,
        step=0.05,
        help="Confianza minima para aceptar una prediccion. Valores bajos = mas detecciones pero menos precisas."
    )

    cooldown = st.slider(
        "Cooldown entre letras (seg)",
        min_value=0.5,
        max_value=3.0,
        value=1.0,
        step=0.1,
        help="Tiempo minimo entre detecciones para evitar letras repetidas."
    )

    velocidad_voz = st.slider(
        "Velocidad de voz",
        min_value=80,
        max_value=250,
        value=150,
        step=10,
        help="Palabras por minuto del texto a voz."
    )

    st.divider()

    # Sección: Señas soportadas
    st.header("📖 Senas soportadas")
    senas = ["A", "B", "C", "D", "E", "F", "G", "H", "I",
             "K", "L", "M", "N", "O", "P", "Q", "R", "S",
             "T", "U", "V", "W", "X", "Y"]
    st.markdown(f"**{len(senas)} letras:** {', '.join(senas)}")
    st.caption("J y Z requieren movimiento (fase avanzada)")

    st.divider()

    # Sección: Info del modelo
    st.header("📊 Estado del modelo")
    st.info("Modelo aun no entrenado. Se integrara en la Fase 3.")

    st.divider()

    # Créditos
    st.caption("SignSpeak © 2026")
    st.caption("5to Bachillerato en Computacion")

# CONTENIDO PRINCIPAL

# --- Header ---
st.markdown('<h1 class="main-title">🤟 SignSpeak</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Traductor de Lenguaje de Senas en Tiempo Real</p>',
            unsafe_allow_html=True)

# Layout principal: video + resultados
col_video, col_result = st.columns([2, 1])

# Columna izquierda: Área de video
with col_video:
    st.subheader("📸 Camara en Vivo")

    if st.session_state.camera_activa:
        # PLACEHOLDER: En Fase 4 aquí irá el video real de la cámara.
        # Por ahora mostramos un placeholder visual.
        st.markdown("""
        <div class="video-placeholder">
            <p style="font-size: 3rem; margin-bottom: 10px;">📷</p>
            <p><strong>Camara activa</strong> (simulacion)</p>
            <p style="font-size: 0.85rem; color: #777;">
                En Fase 4 aqui se mostrara el video real con los landmarks de MediaPipe
            </p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="video-placeholder">
            <p style="font-size: 3rem; margin-bottom: 10px;">🎥</p>
            <p><strong>Camara inactiva</strong></p>
            <p style="font-size: 0.85rem; color: #777;">
                Presiona "Iniciar" en la barra lateral para activar la camara
            </p>
        </div>
        """, unsafe_allow_html=True)

# Columna derecha: Resultados
with col_result:
    st.subheader("🔤 Resultado")

    # Caja de predicción actual
    st.markdown("**Sena detectada:**")
    # PLACEHOLDER: En Fase 4 aquí aparecerá la letra detectada
    st.markdown(
        '<div class="prediction-box empty">—</div>',
        unsafe_allow_html=True
    )

    # Barra de confianza
    st.markdown("**Confianza:**")
    st.progress(0, text="Sin deteccion")

    # Texto acumulado
    st.markdown("**Texto traducido:**")

    texto_mostrar = st.session_state.texto_acumulado or "..."
    st.markdown(
        f'<div class="text-output">{texto_mostrar}</div>',
        unsafe_allow_html=True
    )

    # Botones de acción
    col_clear, col_speak = st.columns(2)
    with col_clear:
        if st.button("🗑️ Limpiar", use_container_width=True):
            st.session_state.texto_acumulado = ""
            st.rerun()
    with col_speak:
        if st.button("🔊 Hablar", use_container_width=True):
            if st.session_state.texto_acumulado:
                st.toast(f"Reproduciendo: {st.session_state.texto_acumulado}")
            else:
                st.toast("No hay texto para reproducir")

# Sección inferior: Información del proyecto
st.divider()

info_col1, info_col2, info_col3 = st.columns(3)

with info_col1:
    st.markdown("""
    <div class="info-card">
        <strong>🧠 Pipeline del sistema</strong><br>
        Camara → MediaPipe → Vector 63D → Random Forest → Texto → Voz
    </div>
    """, unsafe_allow_html=True)

with info_col2:
    st.markdown(f"""
    <div class="info-card">
        <strong>⚙️ Configuracion actual</strong><br>
        Confianza: {confianza:.0%} | Cooldown: {cooldown}s | Voz: {velocidad_voz} wpm
    </div>
    """, unsafe_allow_html=True)

with info_col3:
    st.markdown("""
    <div class="info-card">
        <strong>📊 Estado</strong><br>
        Fase 2: Interfaz web construida. Modelo pendiente (Fase 3).
    </div>
    """, unsafe_allow_html=True)