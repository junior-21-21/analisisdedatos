import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.linear_model import LinearRegression

# Configuracion de graficos
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (10, 6)

# Asegurar directorio
DIR_IMG = "informe_de_trabajo/images"
os.makedirs(DIR_IMG, exist_ok=True)

# Cargar datos
print("Cargando datos...")
df = pd.read_csv("Datos_Tecnologia_Limpios.csv")
# Filtro rapido para limpiar valores vacios
df = df.dropna(subset=['OBS_VALUE'])

# 1. Evolucion Mundial de Internet vs Celulares
print("Generando: Evolución de Internet y Celulares...")
df_global = df.groupby(['INDICATOR', 'TIME_PERIOD'])['OBS_VALUE'].mean().reset_index()

plt.figure(figsize=(12, 6))
df_int = df_global[(df_global['INDICATOR'] == 'WB_WDI_IT_NET_USER_ZS') & (df_global['TIME_PERIOD'] >= 1990)]
df_cel = df_global[(df_global['INDICATOR'] == 'WB_WDI_IT_CEL_SETS_P2') & (df_global['TIME_PERIOD'] >= 1990)]

plt.plot(df_int['TIME_PERIOD'], df_int['OBS_VALUE'], label='% Usuarios Internet', color='blue', linewidth=3)
plt.plot(df_cel['TIME_PERIOD'], df_cel['OBS_VALUE'], label='Celulares (por 100 habs.)', color='green', linestyle='--', linewidth=3)

plt.title('Evolución Mundial: Internet vs Telefonía Móvil (1990-2024)', fontsize=14, pad=15)
plt.xlabel('Año', fontsize=12)
plt.ylabel('Valor', fontsize=12)
plt.legend(fontsize=12)
plt.tight_layout()
plt.savefig(f"{DIR_IMG}/evolucion_internet_celulares.png", dpi=300)
plt.close()

# 2. Top 10 Paises con mayor crecimiento de Internet
print("Generando: Top 10 Crecimiento Internet...")
df_int_all = df[df['INDICATOR'] == 'WB_WDI_IT_NET_USER_ZS']
df_2000 = df_int_all[df_int_all['TIME_PERIOD'] == 2000][['REF_AREA_LABEL', 'OBS_VALUE']].rename(columns={'OBS_VALUE':'Y2000'})
# Ultimo valor
df_recent_int = df_int_all.sort_values('TIME_PERIOD').groupby('REF_AREA_LABEL').tail(1)[['REF_AREA_LABEL', 'OBS_VALUE']].rename(columns={'OBS_VALUE':'Y_Recent'})

df_crec = pd.merge(df_2000, df_recent_int, on='REF_AREA_LABEL')
df_crec['Crecimiento'] = df_crec['Y_Recent'] - df_crec['Y2000']
df_crec = df_crec.sort_values(by='Crecimiento', ascending=False).head(10)

plt.figure(figsize=(10, 6))
sns.barplot(x='Crecimiento', y='REF_AREA_LABEL', data=df_crec, hue='REF_AREA_LABEL', palette='Blues_r', legend=False)
plt.title('Top 10 Países con Mayor Crecimiento en Internet (2000 vs Actualidad)', fontsize=14)
plt.xlabel('Crecimiento en Puntos Porcentuales', fontsize=12)
plt.ylabel('País', fontsize=12)
plt.tight_layout()
plt.savefig(f"{DIR_IMG}/top_crecimiento_internet.png", dpi=300)
plt.close()

# 3. Relación Banda Ancha vs Internet
print("Generando: Correlación Banda Ancha vs Internet...")
df_bb = df[df['INDICATOR'] == 'WB_WDI_IT_NET_BBND_P2']
df_bb_recent = df_bb.sort_values('TIME_PERIOD').groupby('REF_AREA_LABEL').tail(1)
df_int_recent = df_int_all.sort_values('TIME_PERIOD').groupby('REF_AREA_LABEL').tail(1)

df_corr = pd.merge(df_bb_recent[['REF_AREA_LABEL', 'OBS_VALUE']], df_int_recent[['REF_AREA_LABEL', 'OBS_VALUE']], on='REF_AREA_LABEL', suffixes=('_Banda', '_Internet'))

plt.figure(figsize=(8, 6))
sns.regplot(x='OBS_VALUE_Banda', y='OBS_VALUE_Internet', data=df_corr, scatter_kws={'alpha':0.6}, line_kws={'color':'red'})
plt.title('Correlación: Banda Ancha Fija vs Usuarios de Internet', fontsize=14)
plt.xlabel('Banda Ancha Fija (por 100 habs.)', fontsize=12)
plt.ylabel('% Usuarios de Internet', fontsize=12)
plt.tight_layout()
plt.savefig(f"{DIR_IMG}/correlacion_banda_internet.png", dpi=300)
plt.close()

# 4. Brecha Digital
print("Generando: Brecha Digital...")
df_brecha = df_int_recent.sort_values(by='OBS_VALUE', ascending=True).head(10)

plt.figure(figsize=(10, 6))
sns.barplot(x='OBS_VALUE', y='REF_AREA_LABEL', data=df_brecha, hue='REF_AREA_LABEL', palette='Reds_r', legend=False)
plt.title('Brecha Digital: Top 10 Países con Menor Acceso a Internet', fontsize=14)
plt.xlabel('% Usuarios de Internet', fontsize=12)
plt.ylabel('País', fontsize=12)
plt.tight_layout()
plt.savefig(f"{DIR_IMG}/brecha_digital.png", dpi=300)
plt.close()

# 5. Top Servidores Seguros
print("Generando: Top Servidores Seguros...")
df_sec = df[df['INDICATOR'] == 'WB_WDI_IT_NET_SECR_P6']
df_sec_recent = df_sec.sort_values('TIME_PERIOD').groupby('REF_AREA_LABEL').tail(1)
df_sec_top = df_sec_recent.sort_values(by='OBS_VALUE', ascending=False).head(10)

plt.figure(figsize=(10, 6))
sns.barplot(x='OBS_VALUE', y='REF_AREA_LABEL', data=df_sec_top, hue='REF_AREA_LABEL', palette='Greys_r', legend=False)
plt.title('Top 10 Mundial: Servidores Seguros por Millón de Habitantes', fontsize=14)
plt.xlabel('Servidores Seguros (por 1M habs.)', fontsize=12)
plt.ylabel('País', fontsize=12)
plt.tight_layout()
plt.savefig(f"{DIR_IMG}/top_servidores.png", dpi=300)
plt.close()

# 6. Modelo Predictivo
print("Generando: Modelo Predictivo Regresión Lineal...")
df_ml = df_int_all[df_int_all['TIME_PERIOD'] >= 2000].groupby('TIME_PERIOD')['OBS_VALUE'].mean().reset_index()

X = df_ml[['TIME_PERIOD']]
y = df_ml['OBS_VALUE']

modelo = LinearRegression()
modelo.fit(X, y)

X_futuro = pd.DataFrame({'TIME_PERIOD': list(range(2000, 2031))})
y_pred = modelo.predict(X_futuro)
y_pred = [min(v, 100) for v in y_pred] 

plt.figure(figsize=(10, 6))
plt.scatter(X['TIME_PERIOD'], y, color='blue', label='Datos Históricos (Mundial)', s=50)
plt.plot(X_futuro['TIME_PERIOD'], y_pred, color='green', label=f'Línea de Regresión (Predicción a 2030)\nY = {modelo.coef_[0]:.2f}X {modelo.intercept_:.2f}', linewidth=2)
plt.axvline(x=2024, color='red', linestyle='--', label='Actualidad (2024)')

plt.title('Modelo Predictivo Mundial: Crecimiento de Usuarios de Internet', fontsize=14)
plt.xlabel('Año', fontsize=12)
plt.ylabel('% Usuarios de Internet', fontsize=12)
plt.legend(fontsize=11)
plt.tight_layout()
plt.savefig(f"{DIR_IMG}/modelo_predictivo.png", dpi=300)
plt.close()

print(f"✅ Proceso completado. Todas las imágenes generadas en {DIR_IMG}")
