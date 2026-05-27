import ezdxf
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from scipy.optimize import fsolve

# 1. Recuperar los datos de las zapatas calculadas (Solo de C1 a C27)
columnas_nombres = [f"C{i}" for i in range(1, 28)]
cargas_tonf_completas = [410, 437, 414, 419, 431, 443, 437, 424, 413, 438, 
          437, 429, 440, 434, 432, 432, 424, 416, 422, 432, 
          433, 444, 436, 427, 428, 441, 442, 443, 421, 420, 
          438, 445, 432, 441, 429, 435, 413]

cargas_tonf = cargas_tonf_completas[:27]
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

B_dict = {}
for nombre, P_kn in zip(columnas_nombres, cargas_kn):
    def ecuacion_B(B):
        qu = 1.3 * c * Nc + gamma * Df * Nq + 0.4 * gamma * B[0] * Ngamma
        return (qu / FS_req) - (P_kn / (B[0]**2))
    B_teorico = fsolve(ecuacion_B, [1.0])[0]
    B_diseno = np.ceil(B_teorico * 20) / 20.0
    B_dict[nombre] = B_diseno

# 2. Coordenadas (Basadas en correcciones de voz del usuario)
X0 = 0.0
X1 = 5.95   # C6 a C7 (5.95m)
X2 = 13.40  # C5 a C6 (7.45m) -> 5.95 + 7.45 = 13.40
X3 = 16.40  # C4 a C5 (3.00m) -> 13.40 + 3.00 = 16.40

Y0 = 0.0
Y1 = 5.15   # C2 a C6 (5.15m)
Y2 = 10.48  # C6 a C9 (5.33m)
Y3 = 15.81  # C10 a C12 (5.33m)
Y4 = 21.14  # C12 a C15 (5.33m)
Y5 = 26.47  # C15 a C18 (5.33m)
Y6 = 31.80  # C18 a C21 (5.33m)
Y7 = 36.93  # C20 a C27 (5.13m)

coords = {
    'C1': (X0, Y0), 'C2': (X1, Y0), 'C3': (X2, Y0),
    'C7': (X0, Y1), 'C6': (X1, Y1), 'C5': (X2, Y1), 'C4': (X3, Y1),
    'C8': (X0, Y2), 'C9': (X1, Y2), 'C10': (X2, Y2), 'C11': (X3, Y2),
    'C12': (X2, Y3), 'C13': (X3, Y3),
    'C15': (X2, Y4), 'C14': (X3, Y4),
    'C16': (X0, Y5), 'C17': (X1, Y5), 'C18': (X2, Y5), 'C19': (X3, Y5),
    'C23': (X0, Y6), 'C22': (X1, Y6), 'C21': (X2, Y6), 'C20': (X3, Y6),
    'C24': (X0, Y7), 'C25': (X1, Y7), 'C26': (X2, Y7), 'C27': (X3, Y7),
}

# 3. Dibujar PNG
fig, ax = plt.subplots(figsize=(15, 25))

for nombre, (cx, cy) in coords.items():
    B = B_dict[nombre]
    
    # Zapata por defecto (centrada)
    rect_x = cx - B/2
    rect_y = cy - B/2
    
    # Restricción de Lindero Izquierdo
    if abs(cx - X0) < 0.1:
        rect_x = cx - 0.2
        
    # Restricción de Lindero Derecho
    if abs(cx - X3) < 0.1:
        rect_x = cx + 0.2 - B
        
    # Restricción de Lindero Inferior
    if abs(cy - Y0) < 0.1:
        rect_y = cy - 0.2

    # Acomodar Zapatas en X2 para evitar traslape con zapatas de X3 (Gap de 0.20m)
    if abs(cx - X2) < 0.1:
        vecina = None
        for n, (nx, ny) in coords.items():
            if abs(nx - X3) < 0.1 and abs(ny - cy) < 0.1:
                vecina = n
                break
        
        if vecina:
            B_vecina = B_dict[vecina]
            borde_izq_vecina = X3 + 0.2 - B_vecina
            max_borde_der = borde_izq_vecina - 0.20
            if rect_x + B > max_borde_der:
                rect_x = max_borde_der - B

    # Zapata
    rect = patches.Rectangle((rect_x, rect_y), B, B, linewidth=1.5, edgecolor='black', facecolor='#D3D3D3', alpha=0.8)
    ax.add_patch(rect)
    
    # Columna (0.4 x 0.4)
    col_rect = patches.Rectangle((cx - 0.2, cy - 0.2), 0.4, 0.4, linewidth=1.5, edgecolor='black', facecolor='black', zorder=5)
    ax.add_patch(col_rect)
    
    # Texto
    ax.text(cx, cy + B/2 + 0.3, f"{nombre}\n{B}x{B}m", fontsize=9, ha='center', fontweight='bold',
            bbox=dict(facecolor='white', alpha=0.7, edgecolor='none', pad=1), zorder=10)

# Dibujar grilla estructural principal
for x in [X0, X1, X2, X3]:
    ax.axvline(x=x, color='red', linestyle='-.', alpha=0.4, zorder=0)
for y in [Y0, Y1, Y2, Y3, Y4, Y5, Y6, Y7]:
    ax.axhline(y=y, color='red', linestyle='-.', alpha=0.4, zorder=0)

# Añadir Cotas de Referencia en el Gráfico (PNG)
y_dim_h = -3.0
ax.plot([X0, X3], [y_dim_h, y_dim_h], color='blue', linewidth=1)
ax.plot([X0, X0], [Y0, y_dim_h-0.3], color='blue', linewidth=0.5, linestyle=':')
ax.plot([X1, X1], [Y0, y_dim_h-0.3], color='blue', linewidth=0.5, linestyle=':')
ax.plot([X2, X2], [Y0, y_dim_h-0.3], color='blue', linewidth=0.5, linestyle=':')
ax.plot([X3, X3], [Y1, y_dim_h-0.3], color='blue', linewidth=0.5, linestyle=':')

def tick(x, y):
    ax.plot([x-0.2, x+0.2], [y-0.2, y+0.2], color='blue', linewidth=1)

tick(X0, y_dim_h)
tick(X1, y_dim_h)
tick(X2, y_dim_h)
tick(X3, y_dim_h)

ax.text((X0+X1)/2, y_dim_h + 0.3, "5.95 m", ha='center', va='bottom', color='blue', fontsize=11, fontweight='bold')
ax.text((X1+X2)/2, y_dim_h + 0.3, "7.45 m", ha='center', va='bottom', color='blue', fontsize=11, fontweight='bold')
ax.text((X2+X3)/2, y_dim_h + 0.3, "3.00 m", ha='center', va='bottom', color='blue', fontsize=11, fontweight='bold')

# Cotas verticales
x_dim_v = -3.0
ax.plot([x_dim_v, x_dim_v], [Y0, Y7], color='blue', linewidth=1)
for y in [Y0, Y1, Y2, Y3, Y4, Y5, Y6, Y7]:
    ax.plot([x_dim_v-0.3, X0], [y, y], color='blue', linewidth=0.5, linestyle=':')
    ax.plot([x_dim_v-0.2, x_dim_v+0.2], [y-0.2, y+0.2], color='blue', linewidth=1)

ax.text(x_dim_v - 0.3, (Y0+Y1)/2, "5.15 m", ha='right', va='center', color='blue', fontsize=11, fontweight='bold', rotation=90)
ax.text(x_dim_v - 0.3, (Y1+Y2)/2, "5.33 m", ha='right', va='center', color='blue', fontsize=11, fontweight='bold', rotation=90)
ax.text(x_dim_v - 0.3, (Y2+Y3)/2, "5.33 m", ha='right', va='center', color='blue', fontsize=11, fontweight='bold', rotation=90)
ax.text(x_dim_v - 0.3, (Y3+Y4)/2, "5.33 m", ha='right', va='center', color='blue', fontsize=11, fontweight='bold', rotation=90)
ax.text(x_dim_v - 0.3, (Y4+Y5)/2, "5.33 m", ha='right', va='center', color='blue', fontsize=11, fontweight='bold', rotation=90)
ax.text(x_dim_v - 0.3, (Y5+Y6)/2, "5.33 m", ha='right', va='center', color='blue', fontsize=11, fontweight='bold', rotation=90)
ax.text(x_dim_v - 0.3, (Y6+Y7)/2, "5.13 m", ha='right', va='center', color='blue', fontsize=11, fontweight='bold', rotation=90)

ax.set_aspect('equal')
ax.set_xlim(-4, 21)
ax.set_ylim(-4, 40)
ax.set_title("Plano Estructural en Planta", fontsize=18, fontweight='bold', pad=20)
ax.axis('off')

plt.tight_layout()
plt.savefig('plano_zapatas_real.png', dpi=300, bbox_inches='tight')

# 4. Generar DXF
doc = ezdxf.new('R2010')
msp = doc.modelspace()

doc.layers.add("ZAPATAS", color=2)
doc.layers.add("COLUMNAS", color=1)
doc.layers.add("TEXTO", color=7)
doc.layers.add("EJES", color=8, linetype="DASHED")
doc.layers.add("COTAS", color=5)

# Ejes
for x in [X0, X1, X2, X3]:
    msp.add_line((x, -2), (x, Y7+2), dxfattribs={'layer': 'EJES'})
for y in [Y0, Y1, Y2, Y3, Y4, Y5, Y6, Y7]:
    msp.add_line((-2, y), (X3+2, y), dxfattribs={'layer': 'EJES'})

for nombre, (cx, cy) in coords.items():
    B = B_dict[nombre]
    
    rect_x = cx - B/2
    rect_y = cy - B/2
    
    if abs(cx - X0) < 0.1:
        rect_x = cx - 0.2
    elif abs(cx - X3) < 0.1:
        rect_x = cx + 0.2 - B
        
    if abs(cy - Y0) < 0.1:
        rect_y = cy - 0.2

    if abs(cx - X2) < 0.1:
        vecina = None
        for n, (nx, ny) in coords.items():
            if abs(nx - X3) < 0.1 and abs(ny - cy) < 0.1:
                vecina = n
                break
        if vecina:
            B_vecina = B_dict[vecina]
            borde_izq_vecina = X3 + 0.2 - B_vecina
            max_borde_der = borde_izq_vecina - 0.20
            if rect_x + B > max_borde_der:
                rect_x = max_borde_der - B

    # Zapata
    p1 = (rect_x, rect_y)
    p2 = (rect_x + B, rect_y)
    p3 = (rect_x + B, rect_y + B)
    p4 = (rect_x, rect_y + B)
    msp.add_lwpolyline([p1, p2, p3, p4, p1], dxfattribs={'layer': 'ZAPATAS'})
    
    # Columna
    cp1 = (cx - 0.2, cy - 0.2)
    cp2 = (cx + 0.2, cy - 0.2)
    cp3 = (cx + 0.2, cy + 0.2)
    cp4 = (cx - 0.2, cy + 0.2)
    msp.add_lwpolyline([cp1, cp2, cp3, cp4, cp1], dxfattribs={'layer': 'COLUMNAS'})
    
    # Texto
    msp.add_text(f"{nombre} ({B:.2f}x{B:.2f}m)", dxfattribs={'layer': 'TEXTO', 'height': 0.35}).set_placement((cx, cy + B/2 + 0.3))

# Cotas DXF (Líneas y Textos manuales simples)
y_dim = -3.0
msp.add_line((X0, y_dim), (X3, y_dim), dxfattribs={'layer': 'COTAS'})
for x in [X0, X1, X2, X3]:
    msp.add_line((x, Y0 if x!=X3 else Y1), (x, y_dim), dxfattribs={'layer': 'COTAS', 'linetype': 'DASHED'})
    msp.add_line((x-0.2, y_dim-0.2), (x+0.2, y_dim+0.2), dxfattribs={'layer': 'COTAS'})

msp.add_text("5.95 m", dxfattribs={'layer': 'COTAS', 'height': 0.6}).set_placement(((X0+X1)/2 - 0.8, y_dim + 0.3))
msp.add_text("7.45 m", dxfattribs={'layer': 'COTAS', 'height': 0.6}).set_placement(((X1+X2)/2 - 0.8, y_dim + 0.3))
msp.add_text("3.00 m", dxfattribs={'layer': 'COTAS', 'height': 0.6}).set_placement(((X2+X3)/2 - 0.8, y_dim + 0.3))

x_dim = -3.0
msp.add_line((x_dim, Y0), (x_dim, Y7), dxfattribs={'layer': 'COTAS'})
for y in [Y0, Y1, Y2, Y3, Y4, Y5, Y6, Y7]:
    msp.add_line((X0, y), (x_dim, y), dxfattribs={'layer': 'COTAS', 'linetype': 'DASHED'})
    msp.add_line((x_dim-0.2, y-0.2), (x_dim+0.2, y+0.2), dxfattribs={'layer': 'COTAS'})

medidas_v = ["5.15 m", "5.33 m", "5.33 m", "5.33 m", "5.33 m", "5.33 m", "5.13 m"]
ys = [Y0, Y1, Y2, Y3, Y4, Y5, Y6, Y7]
for i in range(7):
    text = msp.add_text(medidas_v[i], dxfattribs={'layer': 'COTAS', 'height': 0.6})
    text.set_placement((x_dim - 0.5, (ys[i]+ys[i+1])/2 - 0.8))
    text.dxf.rotation = 90

doc.saveas("Planos_Cimentacion_Real.dxf")
print("Archivos actualizados con éxito con dimensiones reales y título limpio")
