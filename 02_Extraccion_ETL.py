import pandas as pd

# ==============================================================================
# SCRIPT 02: EXTRACCIÓN Y LIMPIEZA ETL
# Objetivo: Extraer únicamente los datos de Conectividad y Ciberseguridad,
# limpiar valores nulos y estructurar para la base de datos (3FN).
# ==============================================================================

# 1. Rutas de entrada y salida
ruta_archivo = r"c:\Users\quica\Downloads\Conectividad\WB_WDI.csv"
ruta_salida = r"c:\Users\quica\Downloads\Conectividad\Datos_Tecnologia_Limpios.csv"

# 2. Códigos exactos de los indicadores que elegimos del catálogo
codigos_elegidos = [
    'WB_WDI_IT_CEL_SETS_P2', # Telefonía celular móvil por 100 personas (Conectividad)
    'WB_WDI_IT_NET_BBND_P2', # Banda ancha fija por 100 personas (Conectividad)
    'WB_WDI_IT_NET_USER_ZS', # Porcentaje de usuarios de Internet (Conectividad)
    'WB_WDI_IT_NET_SECR_P6'  # Servidores seguros de Internet por 1M (Ciberseguridad)
]

datos_filtrados = []
total_filas = 0

print("Iniciando proceso ETL de Conectividad y Ciberseguridad...")

# 3. Leer el archivo masivo en bloques para no saturar la memoria
for chunk in pd.read_csv(ruta_archivo, chunksize=500000):
    
    # EXTRACCIÓN: Filtramos estrictamente por los 4 códigos elegidos
    filtro = chunk[chunk['INDICATOR'].isin(codigos_elegidos)]
    
    # LIMPIEZA: Eliminamos las filas donde no haya datos (nulos)
    filtro_limpio = filtro.dropna(subset=['OBS_VALUE'])
    
    if not filtro_limpio.empty:
        # TRANSFORMACIÓN: Seleccionamos solo las columnas estructurales
        columnas_utiles = [
            'REF_AREA',         # ID País
            'REF_AREA_LABEL',   # Nombre País
            'INDICATOR',        # ID Indicador
            'INDICATOR_LABEL',  # Nombre Indicador
            'TIME_PERIOD',      # Año
            'OBS_VALUE'         # Valor Numérico
        ]
        datos_filtrados.append(filtro_limpio[columnas_utiles])
        total_filas += len(filtro_limpio)
        print(f"Bloque analizado... Registros limpios encontrados hasta ahora: {total_filas:,}")

# 4. Consolidar, ordenar y guardar
if datos_filtrados:
    df_final = pd.concat(datos_filtrados)
    
    # Ordenar por país, indicador y año para facilitar el análisis de secuencias temporales
    df_final = df_final.sort_values(by=['REF_AREA_LABEL', 'INDICATOR_LABEL', 'TIME_PERIOD'])
    
    # Exportar el CSV final
    df_final.to_csv(ruta_salida, index=False)
    print(f"\n¡ETL Completado! Se guardaron {len(df_final):,} registros consolidados.")
    print(f"Archivo listo para la base de datos: {ruta_salida}")
else:
    print("\nNo se encontraron datos para los indicadores seleccionados.")