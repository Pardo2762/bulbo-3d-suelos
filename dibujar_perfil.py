import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

fig, ax = plt.subplots(figsize=(8, 10))

# Colores y estilos
color_suelo = '#D2B48C'  # Tan / Arena
color_concreto = '#A9A9A9' # Gris concreto
color_terreno = '#8B4513' # Marrón oscuro para la línea de tierra

# Dibujar las capas de suelo
# Capa 1: Relleno / Suelo superior (0 a -1.5m)
rect_capa1 = patches.Rectangle((0, -1.5), 10, 1.5, linewidth=0, facecolor='#DEB887', alpha=0.5)
ax.add_patch(rect_capa1)

# Capa 2: Estrato de apoyo (Arena densa, phi=36) (-1.5m a -6.0m)
rect_capa2 = patches.Rectangle((0, -6.0), 10, 4.5, linewidth=0, facecolor=color_suelo, alpha=0.7)
ax.add_patch(rect_capa2)

# Línea de nivel de terreno
ax.plot([0, 10], [0, 0], color=color_terreno, linewidth=3)
ax.text(0.5, 0.1, "Nivel de Terreno Natural (N.T.N) ± 0.00 m", fontsize=12, fontweight='bold', color=color_terreno)

# Dibujar la Zapata
# B = 2.0 m (promedio representativo), Df = 1.5 m
B = 2.0
espesor_zapata = 0.5
ancho_pedestal = 0.5
centro_x = 5.0
prof_desplante = -1.5

# Base de la zapata
rect_zapata = patches.Rectangle((centro_x - B/2, prof_desplante), B, espesor_zapata, 
                                linewidth=2, edgecolor='black', facecolor=color_concreto, hatch='/')
ax.add_patch(rect_zapata)

# Pedestal
rect_pedestal = patches.Rectangle((centro_x - ancho_pedestal/2, prof_desplante + espesor_zapata), 
                                  ancho_pedestal, abs(prof_desplante) - espesor_zapata + 0.5, 
                                  linewidth=2, edgecolor='black', facecolor=color_concreto, hatch='/')
ax.add_patch(rect_pedestal)

# Acotaciones y Textos
# Df
ax.annotate('', xy=(centro_x - B/2 - 0.5, 0), xytext=(centro_x - B/2 - 0.5, prof_desplante),
            arrowprops=dict(arrowstyle='<->', color='black', lw=2))
ax.text(centro_x - B/2 - 1.2, prof_desplante/2, "Df = 1.50 m", fontsize=12, fontweight='bold', verticalalignment='center')

# Ancho B
ax.annotate('', xy=(centro_x - B/2, prof_desplante - 0.3), xytext=(centro_x + B/2, prof_desplante - 0.3),
            arrowprops=dict(arrowstyle='<->', color='black', lw=2))
ax.text(centro_x, prof_desplante - 0.6, "B (Variable según cálculo)", fontsize=11, fontweight='bold', horizontalalignment='center')

# Propiedades del suelo
texto_propiedades = (
    "ESTRATO DE APOYO\n"
    "Tipo: Arena / Suelo Granular\n"
    r"$\gamma = 18.58$ kN/m$^3$" + "\n"
    r"$\phi = 36^\circ$" + "\n"
    r"$c = 0$ kPa"
)
props = dict(boxstyle='round', facecolor='white', alpha=0.9, edgecolor='gray')
ax.text(7.5, -3.0, texto_propiedades, fontsize=12, verticalalignment='center', bbox=props)

# Título y ajustes
ax.set_title("PERFIL ESTRATIGRÁFICO E IMPLANTACIÓN DE ZAPATA", fontsize=14, fontweight='bold', pad=20)
ax.set_xlim(0, 10)
ax.set_ylim(-6, 1)
ax.axis('off')

plt.tight_layout()
plt.savefig('perfil_estratigrafico.png', dpi=300, bbox_inches='tight')
print("Imagen generada con éxito")
