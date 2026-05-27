import numpy as np
import pandas as pd
from scipy.optimize import fsolve
import xlsxwriter

# Datos de entrada
columnas = [f"C{i}" for i in range(1, 38)]
cargas_tonf = [410, 437, 414, 419, 431, 443, 437, 424, 413, 438, 
          437, 429, 440, 434, 432, 432, 424, 416, 422, 432, 
          433, 444, 436, 427, 428, 441, 442, 443, 421, 420, 
          438, 445, 432, 441, 429, 435, 413]

cargas_kn = np.array(cargas_tonf) * 9.81

# Parámetros (fijos como solicitaste)
phi = 36.0
c = 0.0
gamma = 18.58
Df = 1.50
FS_req = 3.0

# Factores de Terzaghi
phi_arr = np.arange(0, 51)
Nc_arr = np.array([5.70, 6.00, 6.30, 6.62, 6.97, 7.34, 7.73, 8.15, 8.60, 9.09, 9.61, 10.16, 10.76, 11.41, 12.11, 12.86, 13.68, 14.60, 15.52, 16.56, 17.69, 18.92, 20.27, 21.75, 23.36, 25.13, 27.09, 29.24, 31.61, 34.24, 37.16, 40.41, 44.04, 48.09, 52.64, 57.75, 63.53, 70.01, 77.50, 85.97, 95.66, 106.81, 119.67, 134.58, 151.95, 172.28, 196.22, 224.55, 258.28, 298.71, 347.50])
Nq_arr = np.array([1.00, 1.10, 1.22, 1.35, 1.49, 1.64, 1.81, 2.00, 2.21, 2.44, 2.69, 2.98, 3.29, 3.63, 4.02, 4.45, 4.92, 5.45, 6.04, 6.70, 7.44, 8.26, 9.19, 10.23, 11.40, 12.72, 14.21, 15.90, 17.81, 19.98, 22.46, 25.28, 28.52, 32.23, 36.50, 41.44, 47.16, 53.80, 61.55, 70.61, 81.27, 93.85, 108.75, 126.50, 147.74, 173.28, 204.19, 241.80, 287.85, 344.63, 415.14])
Ngamma_arr = np.array([0.00, 0.01, 0.04, 0.06, 0.10, 0.14, 0.20, 0.27, 0.35, 0.44, 0.56, 0.69, 0.85, 1.04, 1.26, 1.52, 1.82, 2.18, 2.59, 3.07, 3.64, 4.31, 5.09, 6.00, 7.08, 8.34, 9.84, 11.60, 13.70, 16.18, 19.13, 22.65, 26.87, 31.94, 38.04, 42.44, 54.36, 65.27, 78.61, 95.03, 100.39, 140.51, 171.99, 211.56, 261.60, 297.50, 407.11, 512.84, 650.67, 831.99, 1072.80])

Nc = np.interp(phi, phi_arr, Nc_arr)
Nq = np.interp(phi, phi_arr, Nq_arr)
Ngamma = np.interp(phi, phi_arr, Ngamma_arr)

resultados = []

for col, P_kn in zip(columnas, cargas_kn):
    def ecuacion_B(B):
        qu = 1.3 * c * Nc + gamma * Df * Nq + 0.4 * gamma * B[0] * Ngamma
        q_adm = qu / FS_req
        q_aplicado = P_kn / (B[0]**2)
        return q_adm - q_aplicado

    B_teorico = fsolve(ecuacion_B, [1.0])[0]
    B_diseno = np.ceil(B_teorico * 20) / 20.0
    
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

df_resultados = pd.DataFrame(resultados)

# Crear archivo Excel
writer = pd.ExcelWriter('Taller_2_AA_Zapatas.xlsx', engine='xlsxwriter')
workbook = writer.book

# Formatos
f_title = workbook.add_format({'bold': True, 'font_size': 14, 'bg_color': '#1F4E78', 'font_color': 'white', 'border': 1})
f_bold = workbook.add_format({'bold': True, 'font_size': 12, 'bg_color': '#D9E1F2', 'border': 1})
f_text = workbook.add_format({'font_size': 11})

# Hoja 1: Resultados
df_resultados.to_excel(writer, sheet_name='Resultados_Diseño', index=False)
worksheet1 = writer.sheets['Resultados_Diseño']
worksheet1.set_column('A:H', 15)

# Hoja 2: Memoria de Cálculo (SOLO PARA LA PRIMERA ZAPATA)
ws_mem = workbook.add_worksheet('Memoria_Calculo')
ws_mem.set_column('A:A', 100)

zapata_ej = df_resultados.iloc[0]
B_dis = zapata_ej['B Diseño (m)']
P_kn_ej = zapata_ej['Carga (kN)']

q_u_ej = 1.3 * c * Nc + gamma * Df * Nq + 0.4 * gamma * B_dis * Ngamma
q_adm_ej = q_u_ej / FS_req
q_aplicado_ej = P_kn_ej / (B_dis**2)

row = 0
ws_mem.write(row, 0, f"MEMORIA DE CÁLCULO DETALLADA: ZAPATA {zapata_ej['Columna']} (B = {B_dis} m)", f_title); row += 2

ws_mem.write(row, 0, "1. Proceso de Cálculo de Factores de Capacidad de Carga (Nc, Nq, Nγ)", f_bold); row += 1
ws_mem.write(row, 0, f"Utilizando las ecuaciones analíticas de Terzaghi para falla por corte general con ángulo de fricción φ = {phi:.1f}°:", f_text); row += 1
ws_mem.write(row, 0, f"φ_rad = {phi:.1f} * π / 180 = {phi * np.pi / 180:.4f} rad", f_text); row += 1
a_val = np.exp((0.75*np.pi - (phi*np.pi/180)/2)*np.tan(phi*np.pi/180))
ws_mem.write(row, 0, f"a = e^((3π/4 - φ_rad/2) * tan(φ_rad)) = {a_val:.4f}", f_text); row += 1
ws_mem.write(row, 0, f"Nq = a^2 / (2 * cos^2(45° + φ/2)) = {a_val**2 / (2 * np.cos(np.radians(45 + phi/2))**2):.2f}", f_text); row += 1
ws_mem.write(row, 0, f"Nc = (Nq - 1) * cot(φ) = ({Nq:.2f} - 1) * {1/np.tan(np.radians(phi)):.4f} = {Nc:.2f}", f_text); row += 1
ws_mem.write(row, 0, f"Nγ (a partir de la tabla empírica de Terzaghi) = {Ngamma:.2f}", f_text); row += 2

ws_mem.write(row, 0, "2. Recopilación de Parámetros de Diseño", f_bold); row += 1
ws_mem.write(row, 0, f"Carga Aplicada (P): {P_kn_ej:.2f} kN", f_text); row += 1
ws_mem.write(row, 0, f"Ancho de Diseño Constructivo (B): {B_dis:.2f} m", f_text); row += 1
ws_mem.write(row, 0, f"Cohesión (c): {c:.2f} kPa", f_text); row += 1
ws_mem.write(row, 0, f"Peso Específico (γ): {gamma:.2f} kN/m³", f_text); row += 1
ws_mem.write(row, 0, f"Prof. Desplante (Df): {Df:.2f} m", f_text); row += 2

ws_mem.write(row, 0, "3. Cálculo de los Componentes del Esfuerzo Último (q_u)", f_bold); row += 1
ws_mem.write(row, 0, "La ecuación general de Terzaghi para zapata cuadrada se divide en tres componentes:", f_text); row += 1
ws_mem.write(row, 0, "q_u = q_cohesión + q_sobrecarga + q_peso", f_text); row += 1
ws_mem.write(row, 0, f"Aporte de Cohesión: 1.3 * c * Nc = 1.3 * {c:.2f} * {Nc:.2f} = {1.3*c*Nc:.2f} kPa", f_text); row += 1
ws_mem.write(row, 0, f"Aporte de Sobrecarga: γ * Df * Nq = {gamma:.2f} * {Df:.2f} * {Nq:.2f} = {gamma*Df*Nq:.2f} kPa", f_text); row += 1
ws_mem.write(row, 0, f"Aporte del Peso del Suelo: 0.4 * γ * B * Nγ = 0.4 * {gamma:.2f} * {B_dis:.2f} * {Ngamma:.2f} = {0.4*gamma*B_dis*Ngamma:.2f} kPa", f_text); row += 1
ws_mem.write(row, 0, f"Sumando los 3 aportes obtenemos el Esfuerzo Último Total (q_u) = {q_u_ej:.2f} kPa", f_text); row += 2

ws_mem.write(row, 0, "4. Esfuerzo Admisible Requerido (q_adm)", f_bold); row += 1
ws_mem.write(row, 0, f"q_adm = q_u / FS = {q_u_ej:.2f} / {FS_req:.2f} = {q_adm_ej:.2f} kPa", f_text); row += 2

ws_mem.write(row, 0, "5. Esfuerzo de Contacto Real (q_aplicado)", f_bold); row += 1
ws_mem.write(row, 0, f"q_aplicado = P / B^2 = {P_kn_ej:.2f} / ({B_dis:.2f}^2) = {q_aplicado_ej:.2f} kPa", f_text); row += 2

ws_mem.write(row, 0, "6. Comprobación del Factor de Seguridad Real (FS_real)", f_bold); row += 1
ws_mem.write(row, 0, f"FS_real = q_u / q_aplicado = {q_u_ej:.2f} / {q_aplicado_ej:.2f} = {zapata_ej['FS Real']:.3f}", f_text); row += 1
ws_mem.write(row, 0, f"Como {zapata_ej['FS Real']:.3f} >= {FS_req}, el diseño CUMPLE satisfactoriamente.", f_text); row += 2

# Hoja 3: Explicación Teórica
ws_teo = workbook.add_worksheet('Explicacion_Teorica')
ws_teo.set_column('A:A', 120)
row_t = 0

ws_teo.write(row_t, 0, "PROCEDIMIENTO DE DISEÑO DE ZAPATAS CUADRADAS (TEORÍA DE TERZAGHI)", f_title); row_t += 2

ws_teo.write(row_t, 0, "Paso 1: Obtención de Factores de Capacidad de Carga", f_bold); row_t += 1
ws_teo.write(row_t, 0, "Basado en el ángulo de fricción interna del suelo (φ), se hallan los factores correspondientes usando la tabla oficial de Terzaghi: Nc, Nq y Nγ.", f_text); row_t += 2

ws_teo.write(row_t, 0, "Paso 2: Cálculo del Esfuerzo Último (q_u)", f_bold); row_t += 1
ws_teo.write(row_t, 0, "La ecuación de capacidad portante de Terzaghi para zapatas cuadradas es:", f_text); row_t += 1
ws_teo.write(row_t, 0, "q_u = 1.3 * c * Nc + γ * Df * Nq + 0.4 * γ * B * Nγ", f_text); row_t += 2

ws_teo.write(row_t, 0, "Paso 3: Factor de Seguridad y Esfuerzo Admisible", f_bold); row_t += 1
ws_teo.write(row_t, 0, "El esfuerzo admisible del suelo se encuentra dividiendo el esfuerzo último por el Factor de Seguridad (FS):", f_text); row_t += 1
ws_teo.write(row_t, 0, "q_adm = q_u / FS", f_text); row_t += 2

ws_teo.write(row_t, 0, "Paso 4: Equilibrio y Optimización No Lineal", f_bold); row_t += 1
ws_teo.write(row_t, 0, "El esfuerzo aplicado por la columna (q_aplicado) se define como la carga dividida por el área de la zapata cuadrada (B^2):", f_text); row_t += 1
ws_teo.write(row_t, 0, "q_aplicado = P / B^2", f_text); row_t += 1
ws_teo.write(row_t, 0, "Se busca el valor exacto de B que hace que el esfuerzo aplicado iguale al esfuerzo admisible.", f_text); row_t += 2

ws_teo.write(row_t, 0, "Paso 5: Criterio Constructivo", f_bold); row_t += 1
ws_teo.write(row_t, 0, "El valor teórico de B se aproxima hacia arriba al múltiplo de 5 centímetros más cercano. Finalmente, se recalculan los esfuerzos y el FS real.", f_text); row_t += 2

writer.close()

print("¡Archivo 'Taller_2_AA_Zapatas.xlsx' generado con éxito!")
