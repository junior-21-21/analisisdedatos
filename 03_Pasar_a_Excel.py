import pandas as pd

# ==============================================================================
# SCRIPT 03: EXPORTAR A EXCEL ORDENADO POR TEMAS
# Objetivo: Separar los datos en hojas distintas (Redes, Infraestructura, 
# Ciberseguridad) y poner los años como columnas para facilitar la lectura.
# ==============================================================================

ruta_csv = r"c:\Users\quica\Downloads\Conectividad\Datos_Tecnologia_Limpios.csv"
ruta_excel = r"c:\Users\quica\Downloads\Conectividad\Datos_Por_Temas.xlsx"

print("Leyendo los datos limpios...")
df = pd.read_csv(ruta_csv)

# 1. Definir qué indicadores pertenecen a qué tema
codigos_redes = [
    'WB_WDI_IT_CEL_SETS_P2', # Celulares
    'WB_WDI_IT_NET_BBND_P2', # Banda ancha
    'WB_WDI_IT_NET_USER_ZS'  # Usuarios de internet
]

codigos_servidores = [
    'WB_WDI_IT_NET_SECR_P6'  # Servidores seguros (Aplica para Infraestructura y Ciberseguridad)
]

# 2. Separar (filtrar) los datos por tema
df_redes = df[df['INDICATOR'].isin(codigos_redes)]
df_servidores = df[df['INDICATOR'].isin(codigos_servidores)]

# Función para ordenar: pone País/Indicador a la izquierda y Años como columnas
def ordenar_vista(datos):
    return datos.pivot_table(
        index=['REF_AREA_LABEL', 'INDICATOR_LABEL'], 
        columns='TIME_PERIOD', 
        values='OBS_VALUE'
    )

print("Generando el archivo Excel por temas...")

# 3. Crear el Excel con las hojas separadas
with pd.ExcelWriter(ruta_excel, engine='openpyxl') as writer:
    
    # HOJA 1: Redes
    if not df_redes.empty:
        vista_redes = ordenar_vista(df_redes)
        vista_redes.to_excel(writer, sheet_name='1_Redes')
        
    # HOJA 2: Infraestructura
    if not df_servidores.empty:
        vista_infra = ordenar_vista(df_servidores)
        vista_infra.to_excel(writer, sheet_name='2_Infraestructura')
        
    # HOJA 3: Ciberseguridad
    if not df_servidores.empty:
        vista_ciber = ordenar_vista(df_servidores)
        # La guardamos en su propia hoja para respetar tu clasificación
        vista_ciber.to_excel(writer, sheet_name='3_Ciberseguridad')

print(f"¡Listo! Archivo Excel organizado por temas creado en: {ruta_excel}")