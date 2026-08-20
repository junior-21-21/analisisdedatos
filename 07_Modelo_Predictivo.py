import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression

# ==============================================================================
# SCRIPT 07: MODELO PREDICTIVO (REGRESIÓN LINEAL)
# Objetivo: Predecir la penetración de Internet a nivel mundial para los próximos
# 5 años utilizando Machine Learning (Regresión Lineal).
# ==============================================================================

# 1. Rutas
ruta_csv = r"c:\Users\quica\Downloads\Conectividad\Datos_Tecnologia_Limpios.csv"

print("Cargando datos para el modelo...")
df = pd.read_csv(ruta_csv)

# 2. Filtrar los datos: Nos enfocaremos en el "Porcentaje de usuarios de Internet"
# y calcularemos el promedio mundial por año para ver la tendencia global.
df_internet = df[df['INDICATOR'] == 'WB_WDI_IT_NET_USER_ZS']
df_tendencia = df_internet.groupby('TIME_PERIOD')['OBS_VALUE'].mean().reset_index()

# Filtraremos desde el año 2000 en adelante para que la tendencia sea más representativa
df_tendencia = df_tendencia[df_tendencia['TIME_PERIOD'] >= 2000]

# 3. Definir Variables (X, Y)
# X (Variable Independiente): El Tiempo (Años)
# Y (Variable Dependiente): Porcentaje de población conectada
X = df_tendencia[['TIME_PERIOD']]
y = df_tendencia['OBS_VALUE']

# 4. Construir y entrenar el modelo de Regresión Lineal
print("\nEntrenando algoritmo de Regresión Lineal...")
modelo = LinearRegression()
modelo.fit(X, y)

# 5. Obtener los Coeficientes (La Ecuación de la Recta: Y = mX + b)
m = modelo.coef_[0]       # Pendiente (Crecimiento anual)
b = modelo.intercept_     # Intersección

print("-" * 50)
print(f"VARIABLE INDEPENDIENTE (X): Año")
print(f"VARIABLE DEPENDIENTE (Y): Promedio Mundial de Usuarios de Internet (%)")
print(f"ECUACIÓN DEL MODELO: Y = {m:.4f}*X + ({b:.4f})")
print("-" * 50)
print("INTERPRETACIÓN DEL COEFICIENTE:")
print(f"La pendiente 'm' es {m:.4f}. Esto significa que la tendencia es CRECIENTE.")
print(f"Cada año que pasa, el promedio mundial de usuarios de internet aumenta en {m:.4f} puntos porcentuales.")
print("-" * 50)

# 6. Proyección a futuro (Próximos 5 años)
anios_futuros = pd.DataFrame({'TIME_PERIOD': [2024, 2025, 2026, 2027, 2028, 2029, 2030]})
predicciones = modelo.predict(anios_futuros)

print("PREDICCIÓN PARA LOS PRÓXIMOS AÑOS:")
for anio, pred in zip(anios_futuros['TIME_PERIOD'], predicciones):
    # Limitamos a 100% como máximo lógico
    pred_real = min(pred, 100.0) 
    print(f"-> Año {anio}: {pred_real:.2f} % de usuarios conectados mundialmente")

# 7. Graficar los resultados
plt.figure(figsize=(10, 6))

# Datos históricos (Puntos azules)
plt.scatter(X, y, color='blue', label='Datos Históricos (Promedio Mundial)', zorder=5)

# Línea de regresión histórica
y_pred_historico = modelo.predict(X)
plt.plot(X, y_pred_historico, color='green', linewidth=2, label='Línea de Tendencia (Regresión)')

# Predicciones (Puntos rojos)
plt.scatter(anios_futuros, predicciones, color='red', marker='X', s=100, label='Predicciones (2024-2030)', zorder=5)
plt.plot(anios_futuros, predicciones, color='red', linestyle='dashed', linewidth=2)

plt.title('Modelo Predictivo: Crecimiento Mundial de Usuarios de Internet', fontsize=14, fontweight='bold')
plt.xlabel('Año (Variable X)', fontsize=12)
plt.ylabel('Porcentaje de Población (%) (Variable Y)', fontsize=12)
plt.grid(True, linestyle='--', alpha=0.7)
plt.legend()

plt.tight_layout()
ruta_grafico = r"c:\Users\quica\Downloads\Conectividad\Grafico_Regresion_Internet.png"
plt.savefig(ruta_grafico)
print(f"\n¡Gráfico generado y guardado en: {ruta_grafico}!")
plt.show()
