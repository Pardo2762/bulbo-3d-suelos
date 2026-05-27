import ezdxf
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import pandas as pd
from scipy.optimize import fsolve
import numpy as np
import os

# 1. Recuperar los datos de las zapatas calculadas
columnas = [f"C{i}" for i in range(1, 38)]
cargas_tonf = [410, 437, 414, 419, 431, 443, 437, 424, 413, 438, 
          437, 429, 440, 434, 432, 432, 424, 416, 422, 432, 
          433, 444, 436, 427, 428, 441, 442, 443, 421, 420, 
          438, 445, 432, 441, 429, 435, 413]

cargas_kn = np.array(cargas_tonf) * 9.81
phi = 36.0
c = 0.0
gamma = 18.58
Df = 1.50
FS_req = 3.0

phi_arr = np.arange(0, 51)
Nc_arr = np.array([5.70, 6.00, 6.30, 6.62, 6.97, 7.34, 7.73, 8.15, 8.60, 9.09, 9.61, 10.16, 10.76, 11.41, 12.11, 12.86, 13.68, 14.60, 15.52, 16.56, 17.69, 18.92, 20.27, 21.75, 23.36, 25.13, 27.09, 29.24, 31.61, 34.24, 37.16, 40.41, 44.04, 48.09, 52.64, 57.75, 63.53, 70.01, 77.50, 85.97, 95.66, 106.81, 119.67, 134.58, 151.95, 172.28, 196.22, 224.55, 258.28, 298.71, 347.50])
Nq_arr = np.array([1.00, 1.10, 1.22, 1.35, 1.49, 1.64, 1.81, 2.00, 2.21, 2.44, 2.69, 2.98, 3.29, 3.63, 4.02, 4.45, 4.92, 5.45, 6.04, 6.70, 7.44, 8.26, 9.19, 10.23, 11.40, 12.72, 14.21, 15.90, 17.81, 19.98, 22.46, 25.28, 28.52, 32.23, 36.50, 41.44, 47.16, 53.80, 61.55, 70.61, 81.27, 93.85, 108.75, 126.50, 147.74, 173.28, 204.19, 241.80, 287.85, 344.63, 415.14])
Ngamma_arr = np.array([0.00, 0.01, 0.04, 0.06, 0.10, 0.14, 0.20, 0.27, 0.35, 0.44, 0.56, 0.69, 0.85, 1.04, 1.26, 1.52, 1.82, 2.18, 2.59, 3.07, 3.64, 4.31, 5.09, 6.00, 7.08, 8.34, 9.84, 11.60, 13.70, 16.18, 19.13, 22.65, 26.87, 31.94, 38.04, 42.44, 54.36, 65.27, 78.61, 95.03, 100.39, 140.51, 171.99, 211.56, 261.60, 297.50, 407.11, 512.84, 650.67, 831.99, 1072.80])

Nc = np.interp(phi, phi_arr, Nc_arr)
Nq = np.interp(phi, phi_arr, Nq_arr)
Ngamma = np.interp(phi, phi_arr, Ngamma_arr)

zapatas_B = []
for P_kn in cargas_kn:
    def ecuacion_B(B):
        qu = 1.3 * c * Nc + gamma * Df * Nq + 0.4 * gamma * B[0] * Ngamma
        return (qu / FS_req) - (P_kn / (B[0]**2))
    B_teorico = fsolve(ecuacion_B, [1.0])[0]
    B_diseno = np.ceil(B_teorico * 20) / 20.0
    zapatas_B.append(B_diseno)

# Asignar coordenadas a cada columna (Asumiendo una grilla de 5m x 5m para el esquema)
espaciamiento_x = 5.0
espaciamiento_y = 5.0
coordenadas = []
idx = 0
for fila in range(6):
    for col in range(7):
        if idx < 37:
            coordenadas.append((col * espaciamiento_x, fila * espaciamiento_y))
            idx += 1

# =========================================================
# 2. GENERAR IMAGEN PNG DEL PLANO EN PLANTA
# =========================================================
fig, ax = plt.subplots(figsize=(12, 10))

for i, (nombre, B, (cx, cy)) in enumerate(zip(columnas, zapatas_B, coordenadas)):
    # Dibujar cuadro de la zapata
    rect = patches.Rectangle((cx - B/2, cy - B/2), B, B, linewidth=1.5, edgecolor='black', facecolor='#D3D3D3', alpha=0.8)
    ax.add_patch(rect)
    # Dibujar la columna (pedestal de 0.4x0.4m por defecto)
    col_rect = patches.Rectangle((cx - 0.2, cy - 0.2), 0.4, 0.4, linewidth=1.5, edgecolor='black', facecolor='black')
    ax.add_patch(col_rect)
    # Texto de la columna
    ax.text(cx, cy + B/2 + 0.2, f"{nombre}\n{B}x{B}m", fontsize=8, ha='center', fontweight='bold')

ax.set_aspect('equal')
ax.set_xlim(-3, max(c[0] for c in coordenadas) + 3)
ax.set_ylim(-3, max(c[1] for c in coordenadas) + 3)
ax.set_title("PLANO EN PLANTA - DISTRIBUCIÓN DE ZAPATAS AISLADAS CUADRADAS\nNivel de Desplante (Df) = -1.50 m", fontsize=14, fontweight='bold', pad=20)
ax.axis('off')

# Dibujar ejes de grilla
for x in range(7):
    ax.axvline(x=x*espaciamiento_x, color='red', linestyle='--', alpha=0.3, zorder=0)
for y in range(6):
    ax.axhline(y=y*espaciamiento_y, color='red', linestyle='--', alpha=0.3, zorder=0)

plt.savefig('plano_zapatas.png', dpi=300, bbox_inches='tight')

# =========================================================
# 3. GENERAR ARCHIVO DXF (AUTOCAD)
# =========================================================
doc = ezdxf.new('R2010')
msp = doc.modelspace()

# Crear layers
doc.layers.add("ZAPATAS", color=2) # Amarillo
doc.layers.add("COLUMNAS", color=1) # Rojo
doc.layers.add("TEXTO", color=7) # Blanco
doc.layers.add("EJES", color=8, linetype="DASHED") # Gris

# Dibujar ejes
for x in range(7):
    msp.add_line((x*espaciamiento_x, -5), (x*espaciamiento_x, 30), dxfattribs={'layer': 'EJES'})
for y in range(6):
    msp.add_line((-5, y*espaciamiento_y), (35, y*espaciamiento_y), dxfattribs={'layer': 'EJES'})

for i, (nombre, B, (cx, cy)) in enumerate(zip(columnas, zapatas_B, coordenadas)):
    # Zapata
    p1 = (cx - B/2, cy - B/2)
    p2 = (cx + B/2, cy - B/2)
    p3 = (cx + B/2, cy + B/2)
    p4 = (cx - B/2, cy + B/2)
    msp.add_lwpolyline([p1, p2, p3, p4, p1], dxfattribs={'layer': 'ZAPATAS'})
    
    # Columna
    cp1 = (cx - 0.2, cy - 0.2)
    cp2 = (cx + 0.2, cy - 0.2)
    cp3 = (cx + 0.2, cy + 0.2)
    cp4 = (cx - 0.2, cy + 0.2)
    msp.add_lwpolyline([cp1, cp2, cp3, cp4, cp1], dxfattribs={'layer': 'COLUMNAS'})
    
    # Texto
    msp.add_text(f"{nombre} ({B:.2f}x{B:.2f}m)", dxfattribs={'layer': 'TEXTO', 'height': 0.25}).set_placement((cx, cy + B/2 + 0.2))

doc.saveas("Planos_Cimentacion.dxf")
print("Archivos generados con éxito: plano_zapatas.png y Planos_Cimentacion.dxf")
