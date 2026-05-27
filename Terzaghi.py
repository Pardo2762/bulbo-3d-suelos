import streamlit as st
import numpy as np
import plotly.graph_objects as go

# ==========================================
# 1. CONFIGURACIÓN DE PÁGINA Y ESTILOS
# ==========================================
st.set_page_config(
    page_title="Consolidación de Arcillas | Unipamplona",
    page_icon="📉",
    layout="wide"
)

# Estilos CSS inyectados para diseño académico premium
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    .stApp {
        background-color: #F8FAFC;
    }
    
    .title-box {
        background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%);
        padding: 30px;
        border-radius: 12px;
        color: white;
        text-align: center;
        margin-bottom: 30px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    
    .title-box h1 { color: #FFFFFF; font-weight: 700; font-size: 32px; margin-bottom: 5px; }
    .title-box h3 { color: #94A3B8; font-weight: 400; font-size: 18px; margin-top: 0; }
    .title-box h4 { color: #3B82F6; font-weight: 500; font-size: 16px; margin-top: 5px; }
    
    div[data-testid="metric-container"] {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 5px solid #3B82F6;
        padding: 20px;
        border-radius: 8px;
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1);
    }
    [data-testid="stMetricLabel"] { color: #475569 !important; font-weight: 600; font-size: 15px !important; }
    [data-testid="stMetricValue"] { color: #0F172A !important; font-size: 36px !important; font-weight: 700; }
    
    [data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E2E8F0;
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. ENCABEZADOS PRINCIPALES
# ==========================================
st.markdown("""
<div class="title-box">
    <h1>Asentamiento por Consolidación Unidimensional de Arcillas</h1>
    <h3>Teoría de Terzaghi</h3>
    <h4>Proyecto de Aula - Mecánica de Suelos II - Unipamplona</h4>
</div>
""", unsafe_allow_html=True)

# ==========================================
# 3. BARRA LATERAL (CONTROLES INTERACTIVOS)
# ==========================================
st.sidebar.markdown("### ⚙️ Parámetros del Estrato de Arcilla")

# Espacio reservado para el logo de la universidad
# st.sidebar.image("ruta_al_logo_unipamplona.png", use_container_width=True)

H = st.sidebar.slider(
    "Espesor del estrato, H (m)", 
    min_value=1.0, max_value=20.0, value=5.0, step=0.5,
    help="Grosor total de la capa de arcilla."
)

condicion_drenaje = st.sidebar.selectbox(
    "Condición de Drenaje",
    ["Doble Drenaje (Arena arriba y abajo)", "Simple Drenaje (Arena solo en una cara)"],
    help="Determina la ruta de drenaje del agua intersticial."
)

st.sidebar.markdown("---")
st.sidebar.markdown("#### Propiedades del Suelo")
e0 = st.sidebar.number_input("Relación de vacíos inicial, e₀", min_value=0.3, max_value=3.0, value=0.8, step=0.05)
Cc = st.sidebar.number_input("Índice de compresión, C_c", min_value=0.05, max_value=1.5, value=0.25, step=0.05)
Cv = st.sidebar.number_input("Coeficiente de consolidación, C_v (m²/año)", min_value=0.1, max_value=50.0, value=2.0, step=0.1)

st.sidebar.markdown("---")
st.sidebar.markdown("#### Esfuerzos")
sigma_0 = st.sidebar.number_input("Esfuerzo efectivo inicial, σ'₀ (kPa)", min_value=10.0, max_value=1000.0, value=100.0, step=10.0)
delta_sigma = st.sidebar.number_input("Incremento de esfuerzo, Δσ (kPa)", min_value=10.0, max_value=1000.0, value=50.0, step=10.0)

st.sidebar.caption("Asumiendo arcilla Normalmente Consolidada (NC)")

# ==========================================
# 4. CÁLCULOS MATEMÁTICOS (TERZAGHI)
# ==========================================

# 4.1 Cálculo del Asentamiento Total por Consolidación Primaria (Sc)
# Fórmula para arcillas normalmente consolidadas: Sc = (Cc * H / (1 + e0)) * log10((σ'0 + Δσ) / σ'0)
Sc_metros = (Cc * H / (1 + e0)) * np.log10((sigma_0 + delta_sigma) / sigma_0)
Sc_cm = Sc_metros * 100.0

# 4.2 Distancia máxima de drenaje (Hdr)
if "Doble" in condicion_drenaje:
    Hdr = H / 2.0
else:
    Hdr = H

# 4.3 Generación de arreglos de tiempo para las gráficas
# Array lineal de 0 a 100 años (para la gráfica lineal)
t_lin = np.linspace(0, 100, 300)
# Array logarítmico de 0.01 a 1000 años (para la gráfica logarítmica)
t_log = np.logspace(-2, 3, 500)

def calcular_asentamiento_tiempo(t_array):
    """
    Calcula el asentamiento en un tiempo t dado, utilizando las series matemáticas exactas
    de la teoría de consolidación de Terzaghi para el grado de consolidación U.
    """
    # Factor temporal de Terzaghi
    Tv = (Cv * t_array) / (Hdr ** 2)
    
    # Cálculo del Grado de Consolidación (U) mediante la serie de Taylor-Fourier
    m = np.arange(50)  # Tomamos los primeros 50 términos de la sumatoria infinita
    M = (np.pi / 2.0) * (2 * m + 1)
    
    # Vectorización para rendimiento con Numpy: outer product
    M2 = M**2
    M2_Tv = np.outer(Tv, M2)
    
    # Serie: U = 1 - Sum[ (2 / M^2) * exp(-M^2 * Tv) ]
    terminos_suma = (2.0 / M2) * np.exp(-M2_Tv)
    U = 1.0 - np.sum(terminos_suma, axis=1)
    
    # Para T=0, matemáticamente podría haber pequeños residuos, forzamos a 0 y máx 1
    U = np.clip(U, 0.0, 1.0)
    
    # Asentamiento en el tiempo t (St)
    St = U * Sc_cm
    return St

# Calculamos los asentamientos para ambos arreglos de tiempo
S_lin = calcular_asentamiento_tiempo(t_lin)
S_log = calcular_asentamiento_tiempo(t_log)

# Tiempo para el 50% y 90% de consolidación (valores teóricos comunes)
# Tv_50 = 0.197, Tv_90 = 0.848
t_50 = (0.197 * Hdr**2) / Cv
t_90 = (0.848 * Hdr**2) / Cv

# ==========================================
# 5. VISUALIZACIÓN DE RESULTADOS NUMÉRICOS
# ==========================================
st.markdown("### 📊 Resultados de Consolidación Primaria")

m1, m2, m3 = st.columns(3)
m1.metric("Asentamiento Total Esperado (S_c)", f"{Sc_cm:.2f} cm")
m2.metric("Tiempo para el 50% del Asentamiento", f"{t_50:.2f} años")
m3.metric("Tiempo para el 90% del Asentamiento", f"{t_90:.2f} años")

st.markdown("---")

# ==========================================
# 6. GRÁFICAS DE ASENTAMIENTO VS TIEMPO (PLOTLY)
# ==========================================
st.markdown("### 📉 Curvas de Evolución del Asentamiento")

col_g1, col_g2 = st.columns(2)

# --- Gráfica 1: Escala Lineal ---
fig1 = go.Figure()
fig1.add_trace(go.Scatter(
    x=t_lin, y=S_lin,
    mode='lines',
    name='Asentamiento',
    line=dict(color='#EF4444', width=3),
    fill='tozeroy', fillcolor='rgba(239, 68, 68, 0.1)'
))
fig1.update_layout(
    title='<b>Curva de Consolidación (Escala Lineal)</b>',
    plot_bgcolor='#FFFFFF', paper_bgcolor='#FFFFFF',
    xaxis=dict(title='Tiempo (años)', showgrid=True, gridcolor='#E2E8F0', zeroline=True, zerolinecolor='#94A3B8'),
    yaxis=dict(
        title='Asentamiento (cm)', showgrid=True, gridcolor='#E2E8F0', zeroline=True, zerolinecolor='#94A3B8',
        autorange='reversed' # En mecánica de suelos los asentamientos se grafican hacia abajo
    ),
    hovermode="x unified",
    margin=dict(l=40, r=40, t=60, b=40)
)
col_g1.plotly_chart(fig1, use_container_width=True)

# --- Gráfica 2: Escala Logarítmica ---
fig2 = go.Figure()
fig2.add_trace(go.Scatter(
    x=t_log, y=S_log,
    mode='lines',
    name='Asentamiento',
    line=dict(color='#3B82F6', width=3),
))
# Añadimos líneas punteadas marcando el t50 y t90 para contexto educativo
fig2.add_vline(x=t_50, line_dash="dash", line_color="gray", annotation_text="t50", annotation_position="bottom right")
fig2.add_vline(x=t_90, line_dash="dash", line_color="gray", annotation_text="t90", annotation_position="bottom right")

fig2.update_layout(
    title='<b>Curva de Consolidación (Eje Tiempo Logarítmico)</b>',
    plot_bgcolor='#FFFFFF', paper_bgcolor='#FFFFFF',
    xaxis=dict(
        title='Tiempo (años) - Escala Log', 
        type='log', # <--- Escala logarítmica crucial
        showgrid=True, gridcolor='#E2E8F0', zeroline=False
    ),
    yaxis=dict(
        title='Asentamiento (cm)', showgrid=True, gridcolor='#E2E8F0', zeroline=True, zerolinecolor='#94A3B8',
        autorange='reversed' # Hacia abajo
    ),
    hovermode="x unified",
    margin=dict(l=40, r=40, t=60, b=40)
)
col_g2.plotly_chart(fig2, use_container_width=True)

# ==========================================
# 7. MARCO TEÓRICO ACADÉMICO
# ==========================================
with st.expander("📚 Ver base teórica de la Consolidación 1D (Terzaghi)"):
    st.markdown("""
    ### Teoría de Consolidación Unidimensional de Terzaghi
    La consolidación de arcillas saturadas implica la reducción de volumen de los vacíos en el suelo a medida que el agua es expulsada lentamente bajo la aplicación de una carga externa $\\Delta\\sigma$.
    
    #### 1. Asentamiento Total ($S_c$)
    Para arcillas Normalmente Consolidadas (NC), el asentamiento máximo esperado al final de la disipación de la presión de poros se rige por el Índice de Compresión ($C_c$):
    $$ S_c = \\frac{C_c H}{1 + e_0} \\log_{10}\\left(\\frac{\\sigma'_0 + \\Delta\\sigma}{\\sigma'_0}\\right) $$
    
    #### 2. Grado de Consolidación ($U$) y Factor de Tiempo ($T_v$)
    El asentamiento en cualquier instante de tiempo $t$ es proporcional al grado de consolidación $U(t)$. El tiempo y las propiedades de permeabilidad se agrupan en un parámetro adimensional, el Factor de Tiempo $T_v$:
    $$ T_v = \\frac{C_v \\cdot t}{H_{dr}^2} $$
    Donde $H_{dr}$ es la distancia máxima de drenaje. La solución exacta de la ecuación diferencial parabólica de Terzaghi para el grado de consolidación se expresa como la siguiente serie infinita (la cual este software resuelve numéricamente):
    $$ U = 1 - \\sum_{m=0}^{\\infty} \\frac{2}{M^2} e^{-M^2 T_v} $$
    *(siendo $M = \\frac{\\pi}{2}(2m + 1)$)*
    """)
