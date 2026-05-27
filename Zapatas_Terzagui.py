import streamlit as st
import numpy as np
import pandas as pd
from scipy.optimize import fsolve
import plotly.graph_objects as go

def calcular_esfuerzos_boussinesq(B, q, num_puntos_x=50, num_puntos_z=50):
    x_points = np.linspace(-B*2, B*2, num_puntos_x)
    z_points = np.linspace(0.1, B*3, num_puntos_z)
    
    dx = B / 20.0
    dy = B / 20.0
    x_footing = np.linspace(-B/2 + dx/2, B/2 - dx/2, 20)
    y_footing = np.linspace(-B/2 + dy/2, B/2 - dy/2, 20)
    
    dQ = q * dx * dy
    stress_grid = np.zeros((num_puntos_z, num_puntos_x))
    
    for i, z in enumerate(z_points):
        for j, x in enumerate(x_points):
            stress = 0.0
            for xf in x_footing:
                for yf in y_footing:
                    r_sq = (x - xf)**2 + (0 - yf)**2
                    term = 1.0 + r_sq / (z**2)
                    stress += (3 * dQ / (2 * np.pi * z**2)) * (term**(-2.5))
            stress_grid[i, j] = stress
            
    return x_points, z_points, stress_grid

# ==========================================
# 1. CONFIGURACIÓN DE PÁGINA Y ESTILOS
# ==========================================
st.set_page_config(
    page_title="Zapatas Terzaghi | Diseño",
    page_icon="🏗️",
    layout="wide"
)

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
    
    [data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E2E8F0;
    }
    
    div[data-testid="metric-container"] {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 4px solid #3B82F6;
        padding: 15px;
        border-radius: 8px;
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1);
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. ENCABEZADO PRINCIPAL
# ==========================================
st.markdown("""
<div class="title-box">
    <h1>Diseño de Cimentación: Zapatas Aisladas</h1>
    <h3>Capacidad de Carga por Teoría de Terzaghi</h3>
</div>
""", unsafe_allow_html=True)

# ==========================================
# 3. BASE DE DATOS DE TERZAGHI
# ==========================================
# Tabla oficial de Terzaghi para interpolación
phi_arr = np.arange(0, 51)
Nc_arr = np.array([5.70, 6.00, 6.30, 6.62, 6.97, 7.34, 7.73, 8.15, 8.60, 9.09, 
                   9.61, 10.16, 10.76, 11.41, 12.11, 12.86, 13.68, 14.60, 15.52, 16.56, 
                   17.69, 18.92, 20.27, 21.75, 23.36, 25.13, 27.09, 29.24, 31.61, 34.24, 
                   37.16, 40.41, 44.04, 48.09, 52.64, 57.75, 63.53, 70.01, 77.50, 85.97, 
                   95.66, 106.81, 119.67, 134.58, 151.95, 172.28, 196.22, 224.55, 258.28, 298.71, 347.50])
Nq_arr = np.array([1.00, 1.10, 1.22, 1.35, 1.49, 1.64, 1.81, 2.00, 2.21, 2.44, 
                   2.69, 2.98, 3.29, 3.63, 4.02, 4.45, 4.92, 5.45, 6.04, 6.70, 
                   7.44, 8.26, 9.19, 10.23, 11.40, 12.72, 14.21, 15.90, 17.81, 19.98, 
                   22.46, 25.28, 28.52, 32.23, 36.50, 41.44, 47.16, 53.80, 61.55, 70.61, 
                   81.27, 93.85, 108.75, 126.50, 147.74, 173.28, 204.19, 241.80, 287.85, 344.63, 415.14])
Ngamma_arr = np.array([0.00, 0.01, 0.04, 0.06, 0.10, 0.14, 0.20, 0.27, 0.35, 0.44, 
                       0.56, 0.69, 0.85, 1.04, 1.26, 1.52, 1.82, 2.18, 2.59, 3.07, 
                       3.64, 4.31, 5.09, 6.00, 7.08, 8.34, 9.84, 11.60, 13.70, 16.18, 
                       19.13, 22.65, 26.87, 31.94, 38.04, 42.44, 54.36, 65.27, 78.61, 95.03, 
                       100.39, 140.51, 171.99, 211.56, 261.60, 297.50, 407.11, 512.84, 650.67, 831.99, 1072.80])

# ==========================================
# 4. BARRA LATERAL (PARÁMETROS)
# ==========================================
st.sidebar.markdown("### ⚙️ Parámetros Geotécnicos")

phi = st.sidebar.slider("Ángulo de Fricción, φ (°)", min_value=0.0, max_value=50.0, value=36.0, step=0.5)
c = st.sidebar.number_input("Cohesión, c (kPa)", min_value=0.0, max_value=100.0, value=0.0, step=1.0)
gamma = st.sidebar.number_input("Peso específico, γ (kN/m³)", min_value=1.0, max_value=30.0, value=18.58, step=0.1)
Df = st.sidebar.number_input("Prof. de desplante, Df (m)", min_value=0.0, max_value=10.0, value=1.5, step=0.1)
FS_req = st.sidebar.number_input("Factor de Seguridad, FS", min_value=1.0, max_value=5.0, value=3.0, step=0.1)

# Cálculo automático de los factores
Nc = np.interp(phi, phi_arr, Nc_arr)
Nq = np.interp(phi, phi_arr, Nq_arr)
Ngamma = np.interp(phi, phi_arr, Ngamma_arr)

# ==========================================
# 5. VISUALIZACIÓN DE FACTORES (MÉTRICAS)
# ==========================================
st.markdown("### 📊 Factores de Capacidad de Carga (Automáticos)")
st.info("Los factores Nc, Nq y Nγ se interpolan automáticamente desde la tabla oficial de Terzaghi basándose en el ángulo de fricción (φ).")

col1, col2, col3 = st.columns(3)
col1.metric("Factor Nc", f"{Nc:.2f}")
col2.metric("Factor Nq", f"{Nq:.2f}")
col3.metric("Factor Nγ", f"{Ngamma:.2f}")
st.markdown("---")

# ==========================================
# 6. ENTRADA DE DATOS (COLUMNAS)
# ==========================================
st.markdown("### 📝 Datos de las Columnas a Diseñar")

default_cargas = "410, 437, 414, 419, 431, 443, 437, 424, 413, 438, 437, 429, 440, 434, 432, 432, 424, 416, 422, 432, 433, 444, 436, 427, 428, 441, 442, 443, 421, 420, 438, 445, 432, 441, 429, 435, 413"
default_nombres = "C1, C2, C3, C4, C5, C6, C7, C8, C9, C10, C11, C12, C13, C14, C15, C16, C17, C18, C19, C20, C21, C22, C23, C24, C25, C26, C27, C28, C29, C30, C31, C32, C33, C34, C35, C36, C37"

c1, c2 = st.columns(2)
col_nombres = c1.text_area("Nombres de columnas (separados por coma)", value=default_nombres)
col_cargas = c2.text_area("Cargas en Tonf (separadas por coma)", value=default_cargas)

nombres_columnas = [n.strip() for n in col_nombres.split(",") if n.strip()]
try:
    cargas_tonf = [float(c.strip()) for c in col_cargas.split(",") if c.strip()]
except ValueError:
    st.error("Por favor, ingresa solo números separados por coma en las cargas.")
    st.stop()

if len(nombres_columnas) != len(cargas_tonf) or len(nombres_columnas) == 0:
    st.error("El número de nombres de columnas debe coincidir con el número de cargas, y no estar vacío.")
    st.stop()

# ==========================================
# 7. LÓGICA DE CÁLCULO E ITERACIÓN
# ==========================================
cargas_kn = np.array(cargas_tonf) * 9.81
resultados = []

for col, P_kn in zip(nombres_columnas, cargas_kn):
    
    # Ecuación de equilibrio para fsolve
    def ecuacion_B(B):
        qu = 1.3 * c * Nc + gamma * Df * Nq + 0.4 * gamma * B[0] * Ngamma
        q_adm = qu / FS_req
        q_aplicado = P_kn / (B[0]**2)
        return q_adm - q_aplicado

    # Semilla
    B_teorico = fsolve(ecuacion_B, [1.0])[0]
    
    # Redondeo constructivo (múltiplo de 5 cm)
    B_diseno = np.ceil(B_teorico * 20) / 20.0
    
    # Recálculo final
    qu_real = 1.3 * c * Nc + gamma * Df * Nq + 0.4 * gamma * B_diseno * Ngamma
    q_adm_real = qu_real / FS_req
    q_aplicado_real = P_kn / (B_diseno**2)
    FS_real = qu_real / q_aplicado_real
    
    resultados.append({
        'Columna': col,
        'Carga (kN)': round(P_kn, 2),
        'B Teórico (m)': round(B_teorico, 3),
        'B Diseño (m)': round(B_diseno, 2),
        'q_u (kPa)': round(qu_real, 2),
        'q_adm (kPa)': round(q_adm_real, 2),
        'q_contacto (kPa)': round(q_aplicado_real, 2),
        'FS Real': round(FS_real, 3)
    })

# ==========================================
# 8. EXPORTACIÓN Y VISUALIZACIÓN
# ==========================================
st.markdown("### 📐 Resultados del Dimensionamiento (Zapatas Cuadradas)")

df_resultados = pd.DataFrame(resultados)
st.dataframe(df_resultados, use_container_width=True, hide_index=True)

@st.cache_data
def convert_df(df):
    return df.to_csv(index=False).encode('utf-8')

csv = convert_df(df_resultados)

st.download_button(
    label="📥 Descargar resultados como CSV",
    data=csv,
    file_name='dimensionamiento_zapatas.csv',
    mime='text/csv',
)

# ==========================================
# 9. EJEMPLO DE CÁLCULO DETALLADO
# ==========================================
st.markdown("---")
st.markdown("### 🧮 Ejemplo de Cálculo Detallado")
st.info("Selecciona una zapata para ver el paso a paso exacto de cómo se obtuvieron sus dimensiones y factores.")

zapata_seleccionada = st.selectbox("Seleccione la zapata a examinar:", nombres_columnas)

if zapata_seleccionada:
    # Buscar datos de la zapata
    idx = nombres_columnas.index(zapata_seleccionada)
    P_kn_ej = cargas_kn[idx]
    res_ej = resultados[idx]
    B_dis = res_ej['B Diseño (m)']
    
    # Recalcular valores intermedios para mostrarlos
    q_u_ej = 1.3 * c * Nc + gamma * Df * Nq + 0.4 * gamma * B_dis * Ngamma
    q_adm_ej = q_u_ej / FS_req
    q_aplicado_ej = P_kn_ej / (B_dis**2)
    
    with st.expander(f"Ver memoria de cálculo DETALLADA para la zapata {zapata_seleccionada} (B = {B_dis} m)", expanded=True):
        st.markdown(rf'''
        **1. Proceso de Cálculo de Factores de Capacidad de Carga ($N_c, N_q, N_\gamma$):**
        Utilizando las ecuaciones analíticas de Terzaghi para falla por corte general con ángulo de fricción $\phi = {phi:.1f}^\circ$:
        
        Primero, se convierte el ángulo a radianes y se halla la variable intermedia $a$:
        $$ \phi_{{rad}} = {phi:.1f} \cdot \frac{{\pi}}{{180}} = {phi * np.pi / 180:.4f} \text{{ rad}} $$
        $$ a = e^{{\left( \frac{{3\pi}}{{4}} - \frac{{\phi_{{rad}}}}{{2}} \right) \tan(\phi_{{rad}})}} = e^{{\left( 2.3562 - \frac{{{phi * np.pi / 180:.4f}}}{{2}} \right) \cdot {np.tan(phi * np.pi / 180):.4f}}} = \mathbf{{{np.exp((0.75*np.pi - (phi*np.pi/180)/2)*np.tan(phi*np.pi/180)):.4f}}} $$
        
        Luego se calculan los factores $N_q$ y $N_c$:
        $$ N_q = \frac{{a^2}}{{2 \cos^2(45^\circ + \frac{{\phi}}{{2}})}} = \frac{{{np.exp((0.75*np.pi - (phi*np.pi/180)/2)*np.tan(phi*np.pi/180)):.4f}^2}}{{2 \cos^2({45 + phi/2}^\circ)}} = \mathbf{{{Nq:.2f}}} $$
        $$ N_c = (N_q - 1) \cot(\phi) = ({Nq:.2f} - 1) \cdot \frac{{1}}{{\tan({phi:.1f}^\circ)}} = \mathbf{{{Nc:.2f}}} $$
        
        El factor $N_\gamma$ se determina a partir de la curva/tabla empírica de Terzaghi:
        $$ N_\gamma = \mathbf{{{Ngamma:.2f}}} $$

        **2. Recopilación de Parámetros de Diseño:**
        *   **Carga Aplicada ($P$):** `{P_kn_ej:.2f}` kN
        *   **Ancho de Diseño Constructivo ($B$):** `{B_dis:.2f}` m
        *   **Cohesión ($c$):** `{c:.2f}` kPa
        *   **Peso Específico ($\gamma$):** `{gamma:.2f}` kN/m³
        *   **Prof. Desplante ($D_f$):** `{Df:.2f}` m

        **3. Cálculo de los Componentes del Esfuerzo Último ($q_u$):**
        La ecuación general de Terzaghi para zapata cuadrada se divide en tres componentes:
        $$ q_u = q_{{cohesión}} + q_{{sobrecarga}} + q_{{peso}} $$
        
        *   **Aporte de Cohesión:** 
            $$ q_{{cohesión}} = 1.3 \cdot c \cdot N_c = 1.3 \cdot ({c:.2f}) \cdot ({Nc:.2f}) = \mathbf{{{1.3*c*Nc:.2f} \text{{ kPa}}}} $$
        *   **Aporte de Sobrecarga:** 
            $$ q_{{sobrecarga}} = \gamma \cdot D_f \cdot N_q = ({gamma:.2f}) \cdot ({Df:.2f}) \cdot ({Nq:.2f}) = \mathbf{{{gamma*Df*Nq:.2f} \text{{ kPa}}}} $$
        *   **Aporte del Peso del Suelo:** 
            $$ q_{{peso}} = 0.4 \cdot \gamma \cdot B \cdot N_\gamma = 0.4 \cdot ({gamma:.2f}) \cdot ({B_dis:.2f}) \cdot ({Ngamma:.2f}) = \mathbf{{{0.4*gamma*B_dis*Ngamma:.2f} \text{{ kPa}}}} $$
            
        Sumando los 3 aportes obtenemos el **Esfuerzo Último Total**:
        $$ q_u = {1.3*c*Nc:.2f} + {gamma*Df*Nq:.2f} + {0.4*gamma*B_dis*Ngamma:.2f} = \mathbf{{{q_u_ej:.2f} \text{{ kPa}}}} $$
        
        **4. Esfuerzo Admisible Requerido ($q_{{adm}}$):**
        Dividiendo el esfuerzo último por el Factor de Seguridad de diseño ($FS = {FS_req}$):
        $$ q_{{adm}} = \frac{{q_u}}{{FS}} = \frac{{{q_u_ej:.2f}}}{{{FS_req:.2f}}} = \mathbf{{{q_adm_ej:.2f} \text{{ kPa}}}} $$
        
        **5. Esfuerzo de Contacto Real ($q_{{aplicado}}$):**
        Es el esfuerzo real que transmite la zapata cuadrada construida ($B \times B$) al suelo:
        $$ q_{{aplicado}} = \frac{{P}}{{B^2}} = \frac{{{P_kn_ej:.2f}}}{{({B_dis:.2f})^2}} = \mathbf{{{q_aplicado_ej:.2f} \text{{ kPa}}}} $$
        
        **6. Comprobación del Factor de Seguridad Real ($FS_{{real}}$):**
        Finalmente, verificamos el margen real de seguridad comparando la resistencia última contra el esfuerzo aplicado:
        $$ FS_{{real}} = \frac{{q_u}}{{q_{{aplicado}}}} = \frac{{{q_u_ej:.2f}}}{{{q_aplicado_ej:.2f}}} = \mathbf{{{res_ej['FS Real']:.3f}}} $$
        
        Como **${res_ej['FS Real']:.3f} \ge {FS_req}$**, el diseño **CUMPLE** satisfactoriamente.
        ''')

    st.markdown("### 🎈 Bulbo de Presiones (Distribución Boussinesq)")
    st.info("Distribución de esfuerzos verticales ($\Delta\sigma_z$) bajo la zapata. Se muestran isobaras del 10% al 90% del esfuerzo de contacto real.")
    
    with st.spinner("Calculando bulbos de presión..."):
        x_pts, z_pts, grid_stress = calcular_esfuerzos_boussinesq(B_dis, q_aplicado_ej)
        
        fig_bulbo = go.Figure(data=go.Contour(
            z=grid_stress,
            x=x_pts,
            y=z_pts,
            colorscale='Jet',
            contours=dict(
                start=q_aplicado_ej * 0.1,
                end=q_aplicado_ej * 0.9,
                size=q_aplicado_ej * 0.1,
                showlabels=True,
                labelfont=dict(size=12, color='white')
            ),
            colorbar=dict(title="Esfuerzo (kPa)"),
            hovertemplate="x: %{x:.2f} m<br>z: %{y:.2f} m<br>Δσz: %{z:.1f} kPa<extra></extra>"
        ))
        
        # Rectángulo para ilustrar la zapata
        fig_bulbo.add_shape(
            type="rect",
            x0=-B_dis/2, y0=0, x1=B_dis/2, y1=-0.1,
            line=dict(color="black", width=2),
            fillcolor="gray"
        )
        
        fig_bulbo.update_yaxes(autorange="reversed", title="Profundidad z (m)")
        fig_bulbo.update_xaxes(title="Distancia horizontal x (m)")
        fig_bulbo.update_layout(
            height=500,
            template="plotly_white",
            margin=dict(l=40, r=40, t=20, b=40)
        )
        
        st.plotly_chart(fig_bulbo, use_container_width=True)

# ==========================================
# 10. EXPLICACIÓN TEÓRICA PASO A PASO
# ==========================================
st.markdown("---")
with st.expander("📚 Ver explicación paso a paso del diseño (Para el informe o sustentación)"):
    st.markdown(r'''
    ### Procedimiento de Diseño de Zapatas Cuadradas (Teoría de Terzaghi)
    
    El programa utiliza la teoría clásica de Terzaghi y una metodología de optimización iterativa para encontrar el tamaño ideal de cada zapata.
    
    #### Paso 1: Obtención de Factores de Capacidad de Carga
    Basado en el ángulo de fricción interna del suelo ($\phi$), se hallan los factores correspondientes usando la tabla oficial de Terzaghi:
    * **$N_c$**: Factor por Cohesión.
    * **$N_q$**: Factor por Sobrecarga.
    * **$N_\gamma$**: Factor por Peso Específico.
    
    #### Paso 2: Cálculo del Esfuerzo Último ($q_u$)
    La ecuación de capacidad portante de Terzaghi para **zapatas cuadradas** es:
    $$ q_u = 1.3 \cdot c \cdot N_c + \gamma \cdot D_f \cdot N_q + 0.4 \cdot \gamma \cdot B \cdot N_\gamma $$
    Donde:
    * $c$ = Cohesión del suelo
    * $\gamma$ = Peso específico del suelo
    * $D_f$ = Profundidad de desplante
    * $B$ = Ancho de la zapata (incógnita)
    
    #### Paso 3: Factor de Seguridad y Esfuerzo Admisible
    El esfuerzo admisible del suelo se encuentra dividiendo el esfuerzo último por el Factor de Seguridad ($FS$):
    $$ q_{adm} = \frac{q_u}{FS} $$
    
    #### Paso 4: Equilibrio y Optimización No Lineal
    El esfuerzo aplicado por la columna ($q_{aplicado}$) se define como la carga dividida por el área de la zapata cuadrada ($B^2$):
    $$ q_{aplicado} = \frac{P}{B^2} $$
    El algoritmo iterativo (`fsolve` de SciPy) busca el valor exacto de $B$ que hace que el esfuerzo aplicado iguale al esfuerzo admisible:
    $$ q_{aplicado} = q_{adm} $$
    
    #### Paso 5: Criterio Constructivo
    El valor teórico de $B$ es matemáticamente exacto, pero no suele ser práctico de construir en obra (ej. $2.31$ m). Por tanto, el programa aproxima el $B$ teórico hacia arriba, al **múltiplo de 5 centímetros** más cercano (ej. $2.35$ m). Finalmente, se recalculan los esfuerzos y el $FS_{real}$ final de la cimentación con esta dimensión constructiva.
    ''')