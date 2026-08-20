import pandas as pd

# ==============================================================================
# SCRIPT 01: GENERADOR DE CATÁLOGO DE INDICADORES (DICCIONARIO DE DATOS)
# Objetivo: Extraer una lista única de todos los indicadores disponibles 
# en el archivo masivo para poder seleccionarlos en Excel.
# ==============================================================================

# 1. Rutas (Asegúrate de que la ruta de entrada sea la correcta)
ruta_archivo = r"c:\Users\quica\Downloads\Conectividad\WB_WDI.csv"
ruta_catalogo = r"c:\Users\quica\Downloads\Conectividad\Catalogo_Indicadores.csv"

print("Extrayendo el catálogo de indicadores únicos...")

# 2. Leer SOLO las columnas de los nombres y códigos, eliminando duplicados
df_catalogo = pd.read_csv(ruta_archivo, usecols=['INDICATOR', 'INDICATOR_LABEL']).drop_duplicates()

# 3. Ordenar alfabéticamente para que sea fácil de leer en Excel
df_catalogo = df_catalogo.sort_values(by='INDICATOR_LABEL')

# 4. Guardar el catálogo resultante
df_catalogo.to_csv(ruta_catalogo, index=False)

print(f"¡Catálogo generado! Se encontraron {len(df_catalogo)} indicadores distintos.")
print(f"Abre este archivo en Excel para elegir tus temas: {ruta_catalogo}")