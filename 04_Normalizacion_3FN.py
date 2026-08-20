import pandas as pd

# ==============================================================================
# SCRIPT 04: NORMALIZACIÓN 3FN Y TRADUCCIÓN A ESPAÑOL
# Objetivo: Separar el dataset en tablas relacionales (dim_pais, dim_indicador, 
# fact_tecnologia) y traducir las cabeceras para la base de datos.
# ==============================================================================

# 1. Rutas
ruta_csv = r"c:\Users\quica\Downloads\Conectividad\Datos_Tecnologia_Limpios.csv"
ruta_excel = r"c:\Users\quica\Downloads\Conectividad\Base_Datos_Normalizada.xlsx"

print("Leyendo los datos limpios...")
df = pd.read_csv(ruta_csv)

# ---------------------------------------------------------
# TABLA 1: DIM_PAIS (Eliminando datos repetidos)
# ---------------------------------------------------------
print("Generando tabla dim_pais...")
dim_pais = df[['REF_AREA', 'REF_AREA_LABEL']].drop_duplicates()
dim_pais = dim_pais.rename(columns={
    'REF_AREA': 'id_pais',
    'REF_AREA_LABEL': 'nombre_pais'
})

# ---------------------------------------------------------
# TABLA 2: DIM_INDICADOR (Creando el catálogo en español)
# ---------------------------------------------------------
print("Generando tabla dim_indicador en español...")
datos_indicadores = {
    'id_indicador': [
        'WB_WDI_IT_CEL_SETS_P2', 
        'WB_WDI_IT_NET_BBND_P2', 
        'WB_WDI_IT_NET_USER_ZS', 
        'WB_WDI_IT_NET_SECR_P6'
    ],
    'nombre_indicador': [
        'Suscripciones a telefonía celular móvil',
        'Suscripciones a banda ancha fija',
        'Porcentaje de usuarios de Internet',
        'Servidores seguros de Internet'
    ],
    'categoria': [
        'Redes',
        'Redes',
        'Redes',
        'Ciberseguridad'
    ]
}
dim_indicador = pd.DataFrame(datos_indicadores)

# ---------------------------------------------------------
# TABLA 3: FACT_TECNOLOGIA (Tabla principal, solo con IDs)
# ---------------------------------------------------------
print("Generando tabla fact_tecnologia...")
fact_tecnologia = df[['REF_AREA', 'INDICATOR', 'TIME_PERIOD', 'OBS_VALUE']].copy()
fact_tecnologia = fact_tecnologia.rename(columns={
    'REF_AREA': 'id_pais',
    'INDICATOR': 'id_indicador',
    'TIME_PERIOD': 'anio',
    'OBS_VALUE': 'valor_medido'
})

# ---------------------------------------------------------
# EXPORTAR A EXCEL (3 Hojas separadas)
# ---------------------------------------------------------
print("Guardando el modelo relacional en Excel...")
with pd.ExcelWriter(ruta_excel, engine='openpyxl') as writer:
    dim_pais.to_excel(writer, sheet_name='dim_pais', index=False)
    dim_indicador.to_excel(writer, sheet_name='dim_indicador', index=False)
    fact_tecnologia.to_excel(writer, sheet_name='fact_tecnologia', index=False)

print(f"¡Proceso completado con éxito! Revisa tu archivo en: {ruta_excel}")