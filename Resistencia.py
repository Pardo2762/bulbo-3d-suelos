import numpy as np
import matplotlib.pyplot as plt

# ==========================================
# 1. PARÁMETROS DE ENTRADA (Modificables)
# ==========================================
L = 10.0      # Longitud total de la viga (m)
w = 15.0      # Carga distribuida en toda la viga (kN/m)
P = 40.0      # Carga puntual (kN)
a = 4.0       # Distancia desde el apoyo izquierdo hasta la carga puntual P (m)

# Geometría de la sección transversal (Rectangular)
base = 0.20   # Base de la viga (m)
altura = 0.40 # Altura de la viga (m)

# ==========================================
# 2. CÁLCULO DE REACCIONES (Estática)
# ==========================================
# Sumatoria de momentos en el apoyo izquierdo (A) = 0
# R_B * L - w * L * (L/2) - P * a = 0
R_B = (w * L * (L / 2) + P * a) / L

# Sumatoria de fuerzas en Y = 0
# R_A + R_B - w * L - P = 0
R_A = w * L + P - R_B

print(f"Reacción en el apoyo izquierdo (A): {R_A:.2f} kN")
print(f"Reacción en el apoyo derecho (B): {R_B:.2f} kN")

# ==========================================
# 3. CÁLCULO DE FUERZAS INTERNAS
# ==========================================
# Discretizar la viga en 1000 puntos para una gráfica suave
x = np.linspace(0, L, 1000)

# Inicializar arreglos para Cortante (V) y Momento (M)
V = np.zeros_like(x)
M = np.zeros_like(x)

# Funciones de singularidad para calcular V y M a lo largo de x
for i, xi in enumerate(x):
    # Cortante: Reacción A - carga distribuida hasta xi
    V_temp = R_A - w * xi
    # Si pasamos el punto de la carga puntual, restamos P
    if xi >= a:
        V_temp -= P
    V[i] = V_temp
    
    # Momento flector: Momento de Reacción A - momento de carga distribuida
    M_temp = R_A * xi - w * xi * (xi / 2)
    # Si pasamos la carga puntual, restamos su momento
    if xi >= a:
        M_temp -= P * (xi - a)
    M[i] = M_temp

# ==========================================
# 4. CÁLCULO DE ESFUERZOS MÁXIMOS
# ==========================================
# Propiedades de la sección
Inercia = (base * altura**3) / 12  # Momento de Inercia (m^4)
Area = base * altura               # Área de la sección (m^2)
c = altura / 2                     # Distancia a la fibra extrema (m)

# Valores máximos absolutos de los diagramas
V_max = np.max(np.abs(V))          # Cortante máximo (kN)
M_max = np.max(np.abs(M))          # Momento máximo (kN-m)

# Esfuerzo máximo por flexión (pasando M a N-m)
sigma_max = ( (M_max * 1000) * c ) / Inercia
# Esfuerzo cortante máximo transversal para sección rectangular
tau_max = (3 * (V_max * 1000)) / (2 * Area)

print("-" * 40)
print(f"Cortante Máximo Absoluto: {V_max:.2f} kN")
print(f"Momento Flector Máximo: {M_max:.2f} kN-m")
print(f"Esfuerzo Normal por Flexión Máximo: {sigma_max / 1e6:.2f} MPa")
print(f"Esfuerzo Cortante Transversal Máximo: {tau_max / 1e6:.2f} MPa")
print("-" * 40)

# ==========================================
# 5. GRAFICACIÓN
# ==========================================
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 6))

# Gráfica de Fuerza Cortante
ax1.plot(x, V, color='red', label='Fuerza Cortante (V)')
ax1.fill_between(x, V, alpha=0.3, color='red')
ax1.axhline(0, color='black', linewidth=1)
ax1.set_ylabel('Cortante (kN)')
ax1.set_title('Diagrama de Fuerza Cortante')
ax1.grid(True)

# Gráfica de Momento Flector
ax2.plot(x, M, color='blue', label='Momento Flector (M)')
ax2.fill_between(x, M, alpha=0.3, color='blue')
ax2.axhline(0, color='black', linewidth=1)
ax2.set_xlabel('Posición en la viga x (m)')
ax2.set_ylabel('Momento (kN-m)')
ax2.set_title('Diagrama de Momento Flector')
ax2.grid(True)

plt.tight_layout()
plt.show()