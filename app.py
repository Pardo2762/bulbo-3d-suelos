import streamlit as st
import numpy as np
import plotly.graph_objects as go
from scipy.stats import linregress

# ==========================================
# 1. CONFIGURACIÓN DE PÁGINA Y ESTILOS
# ==========================================
st.set_page_config(
    page_title="Círculos de Mohr | Mecánica de Suelos",
    page_icon="🌍",
    layout="wide"
)

# Diseño limpio, académico y moderno mediante CSS inyectado
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    .stApp {
        background-color: #F8FAFC;
    }
    
    /* Contenedor principal de título */
    .title-box {
        background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%);
        padding: 30px;
        border-radius: 12px;
        color: white;
        text-align: center;
        margin-bottom: 30px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    }
    
    .title-box h1 { color: #FFFFFF; font-weight: 700; font-size: 32px; margin-bottom: 10px; }
    .title-box h3 { color: #94A3B8; font-weight: 400; font-size: 18px; margin-top: 0; }
    
    /* Métricas con diseño de tarjeta / Glassmorphism suave */
    div[data-testid="metric-container"] {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    div[data-testid="metric-container"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
    }
    [data-testid="stMetricLabel"] { color: #475569 !important; font-weight: 600; font-size: 14px !important; }
    [data-testid="stMetricValue"] { color: #2563EB !important; font-size: 32px !important; font-weight: 700; }
    
    /* Paneles laterales */
    [data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E2E8F0;
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. ENCABEZADO PRINCIPAL
# ==========================================
st.markdown("""
<div class="title-box">
    <h1>Análisis de Resistencia al Corte en Suelos</h1>
    <h3>Círculos de Mohr y Envolvente de Falla (Criterio de Mohr-Coulomb)</h3>
</div>
""", unsafe_allow_html=True)

# ==========================================
# 3. ENTRADA DE DATOS (BARRA LATERAL)
# ==========================================
st.sidebar.markdown("### 📊 Datos del Ensayo Triaxial")
st.sidebar.info("Ingresa los valores de los esfuerzos principales al momento de la falla para 3 muestras.")

# Almacenaremos los datos en listas para facilitar cálculos
sigma3_list = []
sigma1_list = []

for i in range(1, 4):
    st.sidebar.markdown(f"#### 🧪 Muestra {i}")
    
    # Valores por defecto que forman una línea de falla coherente
    def_s3 = i * 50.0  # Ej: 50, 100, 150
    def_s1 = def_s3 * 3 + 50  # Ej: 200, 350, 500
    
    # Sliders para Sigma 3 (Esfuerzo Confinante / Menor) y Sigma 1 (Esfuerzo de Falla / Mayor)
    s3 = st.sidebar.slider(f"Esfuerzo Principal Menor, σ₃ (kPa) - M{i}", min_value=0.0, max_value=500.0, value=def_s3, step=5.0)
    
    # Aseguramos que Sigma 1 sea siempre mayor o igual que Sigma 3 para que exista esfuerzo desviador
    s1 = st.sidebar.slider(f"Esfuerzo Principal Mayor, σ₁ (kPa) - M{i}", min_value=float(s3), max_value=1500.0, value=def_s1, step=5.0)
    
    sigma3_list.append(s3)
    sigma1_list.append(s1)
    
st.sidebar.markdown("---")
st.sidebar.caption("Desarrollado para Mecánica de Suelos II")

# Convertimos a arrays de Numpy para operaciones matemáticas
S3 = np.array(sigma3_list)
S1 = np.array(sigma1_list)

# ==========================================
# 4. CÁLCULO MATEMÁTICO DE LOS PARÁMETROS
# ==========================================
# Centro (p) y Radio (q) de cada círculo de Mohr
p = (S1 + S3) / 2.0  # Coordenada X del centro
q = (S1 - S3) / 2.0  # Radio del círculo

# Para encontrar c y phi, usamos el ajuste de la trayectoria de esfuerzos p-q (método MIT).
# La envolvente en el espacio p-q es una recta definida como: q = a + p * tan(alpha)
# Realizamos regresión lineal entre p (X) y q (Y)
slope, intercept, r_value, p_value, std_err = linregress(p, q)

tan_alpha = slope
a = intercept

# Para evitar errores matemáticos si el usuario ingresa datos anómalos 
# (ej. tan_alpha > 1, lo cual viola la teoría de la fricción), limitamos el valor:
tan_alpha = np.clip(tan_alpha, -0.999, 0.999)

# Relaciones matemáticas entre el espacio p-q y el espacio de Mohr (tau-sigma):
# sen(phi) = tan(alpha)
phi_rad = np.arcsin(tan_alpha)
phi_deg = np.degrees(phi_rad)

# c * cos(phi) = a  =>  c = a / cos(phi)
c_kpa = a / np.cos(phi_rad)

# Si los datos matemáticamente dan valores negativos sin sentido físico, los truncamos a 0
c_kpa = max(0.0, c_kpa)
phi_deg = max(0.0, phi_deg)

# ==========================================
# 5. VISUALIZACIÓN DE MÉTRICAS (RESULTADOS)
# ==========================================
st.markdown("### 📈 Parámetros de Resistencia del Suelo")

col1, col2, col3 = st.columns(3)

col1.metric(
    label="Cohesión, c", 
    value=f"{c_kpa:.2f} kPa",
    help="Intersección de la envolvente de falla con el eje del esfuerzo cortante (tau)."
)
col2.metric(
    label="Ángulo de Fricción, φ", 
    value=f"{phi_deg:.2f}°",
    help="Ángulo de inclinación de la envolvente de falla de Mohr-Coulomb."
)
col3.metric(
    label="Correlación Estadística, R²", 
    value=f"{(r_value**2):.4f}",
    help="Indica qué tan bien se ajustan los ensayos a una línea recta (1.0 es perfecto)."
)

st.markdown("---")

# ==========================================
# 6. DIBUJADO DE LA GRÁFICA (PLOTLY)
# ==========================================
st.markdown("### 🧮 Diagrama de Círculos de Mohr")

fig = go.Figure()

# 6.1 Trazar los 3 Círculos de Mohr
colores = ['#3B82F6', '#10B981', '#F59E0B'] # Azul, Verde, Amarillo
colores_fill = ['rgba(59, 130, 246, 0.15)', 'rgba(16, 185, 129, 0.15)', 'rgba(245, 158, 11, 0.15)']

# Theta para parametrizar el semicírculo (0 a 180 grados, usamos radianes)
theta = np.linspace(0, np.pi, 100)

max_sigma = max(S1) # Para saber hasta dónde dibujar el eje X

for i in range(3):
    center = p[i]
    radius = q[i]
    
    # Coordenadas paramétricas del círculo: X = Centro + R*cos(θ), Y = R*sin(θ)
    x_circle = center + radius * np.cos(theta)
    y_circle = radius * np.sin(theta)
    
    # Dibujar el círculo
    fig.add_trace(go.Scatter(
        x=x_circle, y=y_circle,
        mode='lines',
        name=f'Círculo {i+1}',
        line=dict(color=colores[i], width=2),
        fill='toself',
        fillcolor=colores_fill[i]
    ))
    
    # Marcar el punto superior (esfuerzo cortante máximo en ese ensayo)
    fig.add_trace(go.Scatter(
        x=[center], y=[radius],
        mode='markers',
        showlegend=False,
        marker=dict(color=colores[i], size=8),
        hovertemplate=f"M{i+1}<br>Centro (p): {center:.1f} kPa<br>Radio (q): {radius:.1f} kPa<extra></extra>"
    ))

# 6.2 Trazar la Envolvente de Falla (Mohr-Coulomb)
# Ecuación: tau = c + sigma * tan(phi)
sigma_line = np.array([0, max_sigma * 1.1])
tau_line = c_kpa + sigma_line * np.tan(np.radians(phi_deg))

fig.add_trace(go.Scatter(
    x=sigma_line, y=tau_line,
    mode='lines',
    name='Envolvente de Falla',
    line=dict(color='#EF4444', width=3, dash='dash'),
))

# 6.3 Configurar el Layout (Escala 1:1 es CRÍTICA en Círculos de Mohr)
fig.update_layout(
    plot_bgcolor='#FFFFFF',
    paper_bgcolor='#FFFFFF',
    font=dict(family='Inter', color='#334155'),
    xaxis=dict(
        title='<b>Esfuerzo Normal, σ (kPa)</b>',
        showgrid=True, gridcolor='#F1F5F9', zeroline=True, zerolinecolor='#CBD5E0',
        range=[0, max_sigma * 1.1]
    ),
    yaxis=dict(
        title='<b>Esfuerzo Cortante, τ (kPa)</b>',
        showgrid=True, gridcolor='#F1F5F9', zeroline=True, zerolinecolor='#CBD5E0',
        scaleanchor="x",  # <-- ESTO FUERZA A QUE X E Y TENGAN LA MISMA ESCALA (Aspect Ratio = 1)
        scaleratio=1,
        range=[0, max(tau_line) * 1.2]
    ),
    height=600,
    margin=dict(l=40, r=40, t=40, b=40),
    legend=dict(
        orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1,
        bgcolor="rgba(255,255,255,0.8)"
    ),
    hovermode="x unified"
)

# Mostrar la figura interactiva en Streamlit
st.plotly_chart(fig, use_container_width=True)

# ==========================================
# 7. EXPLICACIÓN TEÓRICA ACADÉMICA
# ==========================================
with st.expander("📚 Ver explicación del marco teórico (Para sustentar al profesor)"):
    st.markdown("""
    ### Marco Teórico: Criterio de Mohr-Coulomb
    
    El análisis de falla de los suelos asume la existencia de una relación lineal entre el esfuerzo normal efectivo ($\sigma$) y el esfuerzo cortante ($\tau$) sobre el plano de falla, dada por la ecuación:
    
    $$ \\tau_f = c + \\sigma \\tan(\\phi) $$
    
    Donde:
    * **$c$ (Cohesión):** Es la resistencia al corte intrínseca del suelo cuando el esfuerzo normal es cero. Común en arcillas y limos arcillosos.
    * **$\\phi$ (Ángulo de fricción interna):** Representa el roce o entrelazamiento entre las partículas granulares del suelo.
    
    **Metodología de cálculo computacional implementada:**
    Para determinar los parámetros a partir de múltiples ensayos triaxiales, este programa no intenta graficar rectas tangentes al azar, sino que utiliza el espacio $p-q$ (esfuerzos medios y desviadores máximos) donde:
    * $p = \\frac{\\sigma_1 + \\sigma_3}{2}$ (Centro del círculo)
    * $q = \\frac{\\sigma_1 - \\sigma_3}{2}$ (Radio del círculo)
    
    Realizando una **regresión lineal** sobre los puntos $(p, q)$, se obtiene una recta $q = a + p \\tan(\\alpha)$. Los parámetros de Mohr-Coulomb se derivan matemáticamente usando:
    * $\\phi = \\arcsin(\\tan(\\alpha))$
    * $c = \\frac{a}{\\cos(\\phi)}$
    
    Esta regresión garantiza el mejor ajuste por el método de mínimos cuadrados, siendo una aproximación académica robusta.
    """)
