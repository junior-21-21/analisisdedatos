import os
import sys
import time

import pandas as pd
import pyodbc


SQL_SERVER = os.getenv("SQL_SERVER", "JUNIOR-D21")
SQL_DATABASE = os.getenv("SQL_DATABASE", "Proyecto_BigData")
SQL_DRIVER = os.getenv("SQL_DRIVER", "ODBC Driver 18 for SQL Server")
CSV_PATH = os.path.join(os.path.dirname(__file__), "Datos_Tecnologia_Limpios.csv")

INDICADORES = {
    "WB_WDI_IT_CEL_SETS_P2": ("Suscripciones a telefonía celular móvil", 1),
    "WB_WDI_IT_NET_BBND_P2": ("Suscripciones a banda ancha fija", 1),
    "WB_WDI_IT_NET_USER_ZS": ("Porcentaje de usuarios de Internet", 1),
    "WB_WDI_IT_NET_SECR_P6": ("Servidores seguros de Internet", 2),
}


def crear_conexion() -> pyodbc.Connection:
    cadena = (
        f"DRIVER={{{SQL_DRIVER}}};"
        f"SERVER={SQL_SERVER};"
        f"DATABASE={SQL_DATABASE};"
        "UID=sa;"
        "PWD=123456789;"
        "TrustServerCertificate=yes;"
    )
    return pyodbc.connect(cadena, timeout=8)


def insertar_dimensiones(cursor: pyodbc.Cursor, datos: pd.DataFrame) -> None:
    print("[2/5] Insertando categorias...", flush=True)
    categorias = [(1, "Redes"), (2, "Ciberseguridad")]
    cursor.executemany(
        """
        IF NOT EXISTS (SELECT 1 FROM dim_categoria WHERE id_categoria = ?)
            INSERT INTO dim_categoria (id_categoria, nombre_categoria) VALUES (?, ?);
        """,
        [(id_categoria, id_categoria, nombre) for id_categoria, nombre in categorias],
    )

    print("[3/5] Insertando paises...", flush=True)
    paises = datos[["REF_AREA", "REF_AREA_LABEL"]].drop_duplicates().itertuples(index=False, name=None)
    cursor.executemany(
        """
        IF NOT EXISTS (SELECT 1 FROM dim_pais WHERE id_pais = ?)
            INSERT INTO dim_pais (id_pais, nombre_pais) VALUES (?, ?);
        """,
        [(codigo, codigo, nombre) for codigo, nombre in paises],
    )

    print("[4/5] Insertando indicadores...", flush=True)
    indicadores = [(codigo, nombre, categoria_id) for codigo, (nombre, categoria_id) in INDICADORES.items()]
    cursor.executemany(
        """
        IF NOT EXISTS (SELECT 1 FROM dim_indicador WHERE id_indicador = ?)
            INSERT INTO dim_indicador (id_indicador, nombre_indicador, id_categoria)
            VALUES (?, ?, ?);
        """,
        [(codigo, codigo, nombre, categoria_id) for codigo, nombre, categoria_id in indicadores],
    )


def main() -> None:
    recargar = "--recargar" in sys.argv
    print("[1/5] Leyendo el archivo CSV...", flush=True)
    datos = pd.read_csv(CSV_PATH)
    columnas = {"REF_AREA", "REF_AREA_LABEL", "INDICATOR", "TIME_PERIOD", "OBS_VALUE"}
    faltantes = columnas.difference(datos.columns)
    if faltantes:
        raise ValueError(f"Faltan columnas en el CSV: {sorted(faltantes)}")

    datos = datos.dropna(subset=["REF_AREA", "INDICATOR", "TIME_PERIOD", "OBS_VALUE"]).copy()
    datos["TIME_PERIOD"] = datos["TIME_PERIOD"].astype(int)
    datos["OBS_VALUE"] = datos["OBS_VALUE"].astype(float)
    datos = datos[datos["INDICATOR"].isin(INDICADORES)]
    datos = datos.drop_duplicates(subset=["REF_AREA", "INDICATOR", "TIME_PERIOD"])

    try:
        with crear_conexion() as conexion:
            cursor = conexion.cursor()
            existentes = cursor.execute("SELECT COUNT(*) FROM fact_tecnologia;").fetchone()[0]
            if existentes and recargar:
                print(
                    f"Se reemplazaran {existentes:,} registros de fact_tecnologia...",
                    flush=True,
                )
                cursor.execute("DELETE FROM fact_tecnologia;")
            elif existentes:
                raise RuntimeError(
                    f"La tabla fact_tecnologia ya contiene {existentes:,} registros. "
                    "No se insertaron datos para evitar duplicados. "
                    "Usa --recargar si deseas reemplazarlos."
                )

            insertar_dimensiones(cursor, datos)

            print(f"[5/5] Insertando {len(datos):,} hechos tecnologicos...", flush=True)
            hechos = list(
                datos[["REF_AREA", "INDICATOR", "TIME_PERIOD", "OBS_VALUE"]].itertuples(
                    index=False, name=None
                )
            )
            consulta_hechos = """
                INSERT INTO fact_tecnologia (id_pais, id_indicador, anio, valor_medido)
                VALUES (?, ?, ?, ?);
            """
            cursor.fast_executemany = True
            total = len(hechos)
            tamano_lote = 500
            procesados = 0
            inicio = time.perf_counter()
            for posicion in range(0, total, tamano_lote):
                lote = hechos[posicion : posicion + tamano_lote]
                cursor.executemany(consulta_hechos, lote)
                procesados += len(lote)
                porcentaje = procesados / total * 100
                transcurrido = max(time.perf_counter() - inicio, 0.001)
                velocidad = procesados / transcurrido
                ancho = 30
                llenos = int(ancho * procesados / total)
                barra = "#" * llenos + "." * (ancho - llenos)
                sys.stdout.write(
                    f"\r    [{barra}] {porcentaje:6.2f}% "
                    f"{procesados:,}/{total:,} registros "
                    f"({velocidad:,.0f}/s)"
                )
                sys.stdout.flush()
            print()
            conexion.commit()
            print("Carga completada correctamente.", flush=True)
            print(f"Registros insertados en fact_tecnologia: {len(datos):,}")
    except (pyodbc.Error, ValueError, RuntimeError) as error:
        print("La carga no se completo; no se confirmaron cambios.")
        print(error)


if __name__ == "__main__":
    main()
