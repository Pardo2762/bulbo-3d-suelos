import streamlit as st
import numpy as np
import plotly.graph_objects as go

# ==========================================
# 1. CONFIGURACIÓN DE PÁGINA 
# ==========================================
st.set_page_config(
    page_title="Bulbo 3D Pro | Zapata Corrida",
    page_icon="🔥",
    layout="wide"
)

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    .stApp {
        background-color: #0B0F19; /* Deep space dark mode */
        color: #E2E8F0;
    }
    
    /* Hacer la barra superior transparente sin ocultar el botón del menú en celulares */
    header[data-testid="stHeader"] {
        background: transparent !important;
    }
    .block-container {
        padding-top: 2rem !important;
    }
    
    /* Forzar contraste de texto en todos los elementos base */
    p, span, div, label, li, h1, h2, h3, h4 {
        color: #E2E8F0 !important;
    }
    
    /* El texto de los inputs numéricos (Sonda) necesita alto contraste */
    .stNumberInput input {
        background-color: #111827 !important;
        color: #00F0FF !important;
        border: 1px solid #334155 !important;
        font-weight: 600;
    }
    
    /* Hero Section Animada */
    .hero-container {
        background: linear-gradient(135deg, #FF007A 0%, #7928CA 100%);
        padding: 40px 30px;
        border-radius: 20px;
        color: white;
        text-align: center;
        margin-bottom: 30px;
        box-shadow: 0 10px 40px -10px rgba(121, 40, 202, 0.6);
        position: relative;
        overflow: hidden;
    }
    
    .hero-container::after {
        content: ''; position: absolute; top: 0; left: -100%; width: 50%; height: 100%;
        background: linear-gradient(to right, rgba(255,255,255,0) 0%, rgba(255,255,255,0.3) 50%, rgba(255,255,255,0) 100%);
        animation: shimmer 3s infinite;
        transform: skewX(-20deg);
    }
    @keyframes shimmer { 100% { left: 200%; } }
    
    .hero-container h1 { font-weight: 800; font-size: 46px; margin-bottom: 5px; text-transform: uppercase; letter-spacing: 2px; text-shadow: 0px 4px 10px rgba(0,0,0,0.3); }
    .hero-container h3 { font-weight: 400; font-size: 22px; margin-top: 0; color: rgba(255,255,255,0.9); }
    .hero-badge { background: rgba(0,0,0,0.3); padding: 5px 15px; border-radius: 20px; font-size: 14px; font-weight: 600; display: inline-block; margin-top: 10px; border: 1px solid rgba(255,255,255,0.2); }
    
    /* Sidebar premium */
    [data-testid="stSidebar"] {
        background-color: #111827 !important;
        border-right: 1px solid #1F2937;
    }
    
    /* Tabs modernos */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background-color: #111827;
        border-radius: 12px;
        padding: 10px;
        border: 1px solid #1F2937;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: transparent;
        border-radius: 8px;
        color: #94A3B8;
        padding: 10px 25px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(90deg, #FF007A 0%, #7928CA 100%) !important;
        color: white !important;
        box-shadow: 0 4px 15px rgba(255, 0, 122, 0.4);
    }
    
    /* Métricas Glassmorphism */
    div[data-testid="metric-container"] {
        background: rgba(30, 41, 59, 0.6);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255,255,255,0.05);
        border-top: 4px solid #00F0FF;
        padding: 20px;
        border-radius: 16px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
        transition: transform 0.2s ease;
    }
    div[data-testid="metric-container"]:hover { transform: translateY(-5px); border-top: 4px solid #FF007A; }
    [data-testid="stMetricValue"] { color: #FFFFFF !important; font-size: 38px !important; font-weight: 800; }
    [data-testid="stMetricLabel"] { color: #94A3B8 !important; text-transform: uppercase; letter-spacing: 1px; font-size: 12px !important; }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. ENCABEZADO "HERO"
# ==========================================
st.markdown("""
<div class="hero-container">
    <h1>Bulbos de Presión 3D (Zapata Corrida)</h1>
    <h3>Análisis Geotécnico Avanzado por Teoría de Boussinesq</h3>
    <div class="hero-badge">🚀 Proyecto Senior | Mecánica de Suelos II | Unipamplona</div>
</div>
""", unsafe_allow_html=True)

# ==========================================
# 3. BARRA LATERAL MAGNÉTICA
# ==========================================
st.sidebar.markdown("### ⚙️ Centro de Control")

st.sidebar.markdown("#### 🟦 Zapata 1 (Principal)")
carga_Q = st.sidebar.slider("Carga Q1 (kN/m)", min_value=50.0, max_value=2000.0, value=800.0, step=50.0)
ancho_B = st.sidebar.slider("Ancho B1 (m)", min_value=0.5, max_value=10.0, value=2.5, step=0.1)

st.sidebar.markdown("#### 🟧 Zapata 2 (Interferencia)")
usar_z2 = st.sidebar.checkbox("Activar Zapata 2", value=True)
if usar_z2:
    carga_Q2 = st.sidebar.slider("Carga Q2 (kN/m)", min_value=50.0, max_value=2000.0, value=600.0, step=50.0)
    ancho_B2 = st.sidebar.slider("Ancho B2 (m)", min_value=0.5, max_value=10.0, value=2.0, step=0.1)
    pos_x2 = st.sidebar.slider("Posición X (Zapata 2)", min_value=-15.0, max_value=15.0, value=4.5, step=0.5)
else:
    carga_Q2, ancho_B2, pos_x2 = 0.0, 2.0, 0.0

st.sidebar.markdown("#### 📐 Espacio de Modelado")
auto_prof = st.sidebar.checkbox("Auto-ajustar profundidad (ver bulbo 10%)", value=True)

if auto_prof:
    prof_ideal = max(ancho_B, ancho_B2) * 6.0 if usar_z2 else ancho_B * 6.0
    prof_Z = st.sidebar.slider("Profundidad Máxima Z (m)", min_value=5.0, max_value=150.0, value=float(prof_ideal), step=1.0, disabled=True)
else:
    prof_Z = st.sidebar.slider("Profundidad Máxima Z (m)", min_value=5.0, max_value=150.0, value=12.0, step=1.0)

# ==========================================
# 4. MOTOR DE CÁLCULO VECTORIZADO
# ==========================================
q1 = carga_Q / ancho_B
q2 = carga_Q2 / ancho_B2 if ancho_B2 > 0 else 0.0

resolucion = 150 # Resolución optimizada para cargar más rápido en celulares
x_max = max(prof_Z, abs(pos_x2) + ancho_B2) * 1.2 if usar_z2 else prof_Z * 1.5
    
x = np.linspace(-x_max, x_max, resolucion)
z = np.linspace(0.01, prof_Z, resolucion)
X, Z = np.meshgrid(x, z)

@st.cache_data
def calcular_incremento(X_mesh, Z_mesh, q_carga, ancho, offset_x):
    if q_carga == 0: return np.zeros_like(X_mesh)
    X_rel = X_mesh - offset_x
    a, b = X_rel + (ancho / 2.0), X_rel - (ancho / 2.0)
    return (q_carga / np.pi) * (np.arctan(a / Z_mesh) - np.arctan(b / Z_mesh) + (a * Z_mesh) / (a**2 + Z_mesh**2) - (b * Z_mesh) / (b**2 + Z_mesh**2))

# Computar superposición
delta_sigma_z = calcular_incremento(X, Z, q1, ancho_B, 0.0) + calcular_incremento(X, Z, q2, ancho_B2, pos_x2)
max_stress = np.max(delta_sigma_z)

# Panel superior de métricas
m1, m2, m3 = st.columns(3)
m1.metric("Esfuerzo Máximo Suelo", f"{max_stress:.1f} kPa")
m2.metric("Presión Contacto Z1", f"{q1:.1f} kPa")
m3.metric("Presión Contacto Z2", f"{q2:.1f} kPa" if usar_z2 else "Inactiva")
st.markdown("<br>", unsafe_allow_html=True)

# ==========================================
# 5. TABS INTERACTIVOS (EXPLOSIVOS)
# ==========================================
tab1, tab2, tab3 = st.tabs(["🔥 Bulbo 2D (Interferencia)", "🌌 Superficie 3D", "🎯 Sonda Táctica"])

# ESTILO COMÚN PARA GRÁFICOS
layout_dark = dict(
    plot_bgcolor='#0B0F19', paper_bgcolor='#0B0F19', font=dict(color='#94A3B8', family='Outfit'),
    margin=dict(l=20, r=20, t=60, b=20),
    title_font=dict(color='#FFFFFF', size=22, family='Outfit')
)

# ----------------- TAB 1: CONTOUR 2D -----------------
with tab1:
    fig1 = go.Figure()
    
    # El bulbo máximo (más externo) es el 10% de la presión de contacto
    q_max = max(q1, q2) if usar_z2 else q1
    nivel_10 = q_max * 0.10
    
    # Niveles de isobaras: 10%, 20%, 30%, ..., 100% de la presión de contacto
    num_niveles = 10
    paso = (q_max - nivel_10) / (num_niveles - 1) if num_niveles > 1 else nivel_10
    
    # Isobaras con colorscale Magma
    fig1.add_trace(go.Contour(
        z=delta_sigma_z, x=x, y=z,
        colorscale='Magma',
        line_smoothing=1.3,
        contours=dict(
            showlabels=True,
            labelfont=dict(size=11, color='white', family='Outfit'),
            start=nivel_10,
            end=q_max,
            size=paso
        ),
        colorbar=dict(
            title='<b>Δσz<br>(kPa)</b>',
            thickness=15, len=0.8,
            outlinecolor='rgba(0,0,0,0)',
            ticksuffix=' kPa'
        ),
        hovertemplate="X: %{x:.2f} m<br>Z: %{y:.2f} m<br>Δσz: %{z:.2f} kPa<extra></extra>"
    ))
    
    # Dibujar Zapatas neón con etiquetas
    fig1.add_shape(type="rect", x0=-ancho_B/2, y0=-prof_Z*0.04, x1=ancho_B/2, y1=0, line=dict(color="#00F0FF", width=3), fillcolor="rgba(0, 240, 255, 0.25)")
    fig1.add_annotation(x=0, y=-prof_Z*0.06, text=f"<b>Z1</b> — {q1:.0f} kPa", showarrow=False, font=dict(color="#00F0FF", size=13, family='Outfit'))
    
    if usar_z2:
        fig1.add_shape(type="rect", x0=pos_x2-ancho_B2/2, y0=-prof_Z*0.04, x1=pos_x2+ancho_B2/2, y1=0, line=dict(color="#FF007A", width=3), fillcolor="rgba(255, 0, 122, 0.25)")
        fig1.add_annotation(x=pos_x2, y=-prof_Z*0.06, text=f"<b>Z2</b> — {q2:.0f} kPa", showarrow=False, font=dict(color="#FF007A", size=13, family='Outfit'))
    
    # Línea de superficie del terreno
    fig1.add_shape(type="line", x0=-x_max, y0=0, x1=x_max, y1=0, line=dict(color="#4ADE80", width=2, dash="dot"))
    fig1.add_annotation(x=x_max*0.85, y=-prof_Z*0.03, text="Superficie", showarrow=False, font=dict(color="#4ADE80", size=11))

    fig1.update_layout(**layout_dark, height=550, title="Sección Transversal del Bulbo de Presiones")
    fig1.update_xaxes(title='<b>Distancia X (m)</b>', showgrid=True, gridcolor='#1F2937', zerolinecolor='#334155')
    fig1.update_yaxes(title='<b>Profundidad Z (m)</b>', showgrid=True, gridcolor='#1F2937', autorange="reversed", scaleanchor="x", scaleratio=1)
    st.plotly_chart(fig1, use_container_width=True, config={'displayModeBar': False})

# ----------------- TAB 2: SUPERFICIE 3D -----------------
with tab2:
    st.markdown("### 🌌 Bulbo de Presiones en 3D")
    
    n_capas_3d = st.slider("Capas del bulbo (10% a 100% de q)", min_value=2, max_value=10, value=5, step=1)
    
    st.caption("💡 Bulbo externo = 10% de q · Bulbo interno = 100% de q · Arrastra para rotar · Scroll para zoom")
    
    # Malla 3D — z empieza muy cerca de la superficie para capturar el esfuerzo bajo la zapata
    # ext_y = x_max para que la zapata corrida se vea extendida (infinita en Y)
    res_3d = 50
    ext_y = x_max
    
    x_3d = np.linspace(-x_max, x_max, res_3d)
    y_3d = np.linspace(-ext_y, ext_y, res_3d)
    z_3d = np.linspace(0.001, prof_Z, res_3d)
    X3, Y3, Z3 = np.meshgrid(x_3d, y_3d, z_3d)
    
    # Esfuerzo 3D (constante en Y para zapata corrida)
    esf_3d = calcular_incremento(X3, Z3, q1, ancho_B, 0.0)
    if usar_z2:
        esf_3d = esf_3d + calcular_incremento(X3, Z3, q2, ancho_B2, pos_x2)
    
    # El bulbo máximo (externo) es 10% de q, el mínimo (interno) es 100% de q
    q_max_3d = max(q1, q2) if usar_z2 else q1
    
    fig2 = go.Figure()
    
    # Isosuperficie del bulbo: 10% a 100% de la presión de contacto
    # z_show=True cierra el bulbo en la superficie para que no quede hueco arriba
    fig2.add_trace(go.Isosurface(
        x=X3.flatten(), y=Y3.flatten(), z=Z3.flatten(),
        value=esf_3d.flatten(),
        isomin=q_max_3d * 0.10,
        isomax=q_max_3d * 1.0,
        surface_count=n_capas_3d,
        colorscale='Turbo',
        caps=dict(x_show=False, y_show=False, z_show=True),
        opacity=0.4,
        surface=dict(count=n_capas_3d),
        colorbar=dict(title='Δσz<br>(kPa)', thickness=15, len=0.7, ticksuffix=' kPa'),
        hovertemplate="X: %{x:.1f} m<br>Y: %{y:.1f} m<br>Z: %{z:.1f} m<br>Δσz: %{value:.1f} kPa<extra></extra>",
        lighting=dict(ambient=0.6, diffuse=0.8, specular=0.2, roughness=0.5),
        lightposition=dict(x=100, y=200, z=0)
    ))
    
    # Zapata 1 en superficie
    zap_y_half = ext_y * 0.3
    zap1_x = [-ancho_B/2, ancho_B/2, ancho_B/2, -ancho_B/2, -ancho_B/2]
    zap1_y = [-zap_y_half, -zap_y_half, zap_y_half, zap_y_half, -zap_y_half]
    fig2.add_trace(go.Scatter3d(
        x=zap1_x, y=zap1_y, z=[0]*5,
        mode='lines', line=dict(color='#00F0FF', width=8),
        name='Zapata 1', showlegend=True
    ))
    if usar_z2:
        zap2_x = [pos_x2-ancho_B2/2, pos_x2+ancho_B2/2, pos_x2+ancho_B2/2, pos_x2-ancho_B2/2, pos_x2-ancho_B2/2]
        fig2.add_trace(go.Scatter3d(
            x=zap2_x, y=zap1_y, z=[0]*5,
            mode='lines', line=dict(color='#FF007A', width=8),
            name='Zapata 2', showlegend=True
        ))
    
    fig2.update_layout(
        **layout_dark, height=550,
        scene=dict(
            xaxis_title='X — Transversal (m)',
            yaxis_title='Y — Longitudinal (m)',
            zaxis_title='Z — Profundidad (m)',
            zaxis=dict(autorange='reversed', gridcolor='#1F2937', backgroundcolor='#111827'),
            xaxis=dict(gridcolor='#1F2937', backgroundcolor='#0B0F19'),
            yaxis=dict(gridcolor='#1F2937', backgroundcolor='#0B0F19'),
            camera=dict(
                eye=dict(x=1.6, y=-1.4, z=0.7),
                up=dict(x=0, y=0, z=1)
            ),
            aspectmode='data'
        ),
        legend=dict(
            font=dict(color='white', size=13),
            bgcolor='rgba(17,24,39,0.8)',
            bordercolor='#334155', borderwidth=1
        )
    )
    st.plotly_chart(fig2, use_container_width=True)

# ----------------- TAB 3: SONDA VIRTUAL -----------------
with tab3:
    st.markdown("### 🛰️ Escáner de Esfuerzo Puntual")
    st.info("Ingresa las coordenadas para analizar el incremento exacto de esfuerzo en un punto crítico del suelo.")
    
    c1, c2 = st.columns(2)
    s_x = c1.number_input("Coordenada Horizontal (X)", value=0.0, step=0.5)
    s_z = c2.number_input("Profundidad (Z)", value=2.0, min_value=0.1, step=0.5)
    
    esfuerzo_exacto = calcular_incremento(s_x, s_z, q1, ancho_B, 0.0) + (calcular_incremento(s_x, s_z, q2, ancho_B2, pos_x2) if usar_z2 else 0)
    
    fig3 = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = esfuerzo_exacto,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "<b>Nivel de Tensión (kPa)</b>", 'font': {'size': 24, 'color': 'white'}},
        gauge = {
            'axis': {'range': [None, max(max_stress, 10)], 'tickwidth': 2, 'tickcolor': "white"},
            'bar': {'color': "#FF007A"}, # Color solido neon
            'bgcolor': "#111827",
            'borderwidth': 2,
            'bordercolor': "#334155",
            'steps': [
                {'range': [0, max_stress*0.4], 'color': 'rgba(0, 240, 255, 0.2)'},
                {'range': [max_stress*0.4, max_stress*0.8], 'color': 'rgba(121, 40, 202, 0.3)'},
                {'range': [max_stress*0.8, max_stress*1.5], 'color': 'rgba(255, 0, 122, 0.4)'}],
            'threshold': {'line': {'color': "red", 'width': 4}, 'thickness': 0.75, 'value': max_stress}
        }
    ))
    # Para forzar un color solido moderno en la barra
    fig3.update_traces(gauge_bar_color="#FF007A")
    fig3.update_layout(**layout_dark, height=450)
    
    st.plotly_chart(fig3, use_container_width=True)

    with st.expander("📝 Ver explicación matemática paso a paso para el punto seleccionado", expanded=False):
        # Cálculos de Zapata 1
        X_rel_1 = s_x - 0.0
        a1 = X_rel_1 + (ancho_B / 2.0)
        b1 = X_rel_1 - (ancho_B / 2.0)
        ang1_a = np.arctan(a1 / s_z)
        ang1_b = np.arctan(b1 / s_z)
        term_a1 = (a1 * s_z) / (a1**2 + s_z**2)
        term_b1 = (b1 * s_z) / (b1**2 + s_z**2)
        esf_z1 = (q1 / np.pi) * (ang1_a - ang1_b + term_a1 - term_b1)
        
        st.markdown(r'''
        ### Cálculo de $\Delta\sigma_z$ por Teoría de Elasticidad (Boussinesq para Carga Corrida)
        
        Para encontrar el esfuerzo vertical ($\Delta\sigma_z$) en el punto objetivo ($X = %s$ m, $Z = %s$ m), utilizamos la ecuación analítica para carga rectangular infinita (Zapata Corrida).
        
        La ecuación general es:
        $$ \Delta\sigma_z = \frac{q}{\pi} \left[ \left(\arctan\left(\frac{a}{z}\right) - \arctan\left(\frac{b}{z}\right)\right) + \frac{a \cdot z}{a^2 + z^2} - \frac{b \cdot z}{b^2 + z^2} \right] $$
        
        Donde para cada zapata:
        * $q$: Presión de contacto en la base.
        * $a = (X - X_{centro}) + B/2$: Distancia del punto al extremo derecho de la zapata.
        * $b = (X - X_{centro}) - B/2$: Distancia del punto al extremo izquierdo de la zapata.
        
        #### 1. Cálculo de Influencia de Zapata 1 (Principal)
        *   **Centro:** $X = 0$ m, **Ancho ($B_1$):** `%.2f` m, **Carga ($q_1$):** `%.2f` kPa
        *   **Punto a evaluar:** $X = %.2f$ m, $Z = %.2f$ m
        *   $a_1 = (%.2f - 0) + %.2f/2 = \mathbf{%.2f \text{ m}}$
        *   $b_1 = (%.2f - 0) - %.2f/2 = \mathbf{%.2f \text{ m}}$
        
        Aplicando la fórmula:
        $$ \Delta\sigma_{z1} = \frac{%.2f}{\pi} \left[ \left(\arctan\left(\frac{%.2f}{%.2f}\right) - \arctan\left(\frac{%.2f}{%.2f}\right)\right) + \frac{%.2f \cdot %.2f}{%.2f^2 + %.2f^2} - \frac{%.2f \cdot %.2f}{%.2f^2 + %.2f^2} \right] $$
        $$ \Delta\sigma_{z1} = \mathbf{%.2f \text{ kPa}} $$
        ''' % (s_x, s_z, ancho_B, q1, s_x, s_z, s_x, ancho_B, a1, s_x, ancho_B, b1, 
               q1, a1, s_z, b1, s_z, a1, s_z, a1, s_z, b1, s_z, b1, s_z, esf_z1))
               
        if usar_z2:
            X_rel_2 = s_x - pos_x2
            a2 = X_rel_2 + (ancho_B2 / 2.0)
            b2 = X_rel_2 - (ancho_B2 / 2.0)
            ang2_a = np.arctan(a2 / s_z)
            ang2_b = np.arctan(b2 / s_z)
            term_a2 = (a2 * s_z) / (a2**2 + s_z**2)
            term_b2 = (b2 * s_z) / (b2**2 + s_z**2)
            esf_z2 = (q2 / np.pi) * (ang2_a - ang2_b + term_a2 - term_b2)
            
            st.markdown(r'''
            #### 2. Cálculo de Influencia de Zapata 2 (Interferencia)
            *   **Centro:** $X = %.2f$ m, **Ancho ($B_2$):** `%.2f` m, **Carga ($q_2$):** `%.2f` kPa
            *   $a_2 = (%.2f - %.2f) + %.2f/2 = \mathbf{%.2f \text{ m}}$
            *   $b_2 = (%.2f - %.2f) - %.2f/2 = \mathbf{%.2f \text{ m}}$
            
            Aplicando la misma fórmula de influencia:
            $$ \Delta\sigma_{z2} = \frac{%.2f}{\pi} \left[ \dots \right] = \mathbf{%.2f \text{ kPa}} $$
            
            #### 3. Superposición Total (Principio de Elasticidad Lineal)
            Sumando los incrementos de esfuerzo de todas las estructuras cercanas:
            $$ \Delta\sigma_{z\_total} = \Delta\sigma_{z1} + \Delta\sigma_{z2} = %.2f + %.2f = \mathbf{%.2f \text{ kPa}} $$
            ''' % (pos_x2, ancho_B2, q2, s_x, pos_x2, ancho_B2, a2, s_x, pos_x2, ancho_B2, b2, 
                   q2, esf_z2, esf_z1, esf_z2, esfuerzo_exacto))
        else:
            st.markdown(r'''
            #### 2. Esfuerzo Total
            Dado que la Zapata 2 está inactiva, el esfuerzo total en el suelo es directamente el aportado por la Zapata 1:
            $$ \Delta\sigma_{z\_total} = \mathbf{%.2f \text{ kPa}} $$
            ''' % (esfuerzo_exacto,))
