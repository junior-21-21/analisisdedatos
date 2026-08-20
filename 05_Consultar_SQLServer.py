import os

import pandas as pd
import pyodbc


# Configuracion: servidor confirmado desde SQL Server Management Studio.
SQL_SERVER = os.getenv("SQL_SERVER", "JUNIOR-D21")
SQL_DATABASE = os.getenv("SQL_DATABASE", "Proyecto_BigData")
SQL_DRIVER = os.getenv("SQL_DRIVER", "ODBC Driver 18 for SQL Server")


def crear_conexion() -> pyodbc.Connection:
    """Abre una conexion con SQL Server usando Windows o SQL Authentication."""
    usuario = "sa"
    contrasena = "123456789"
    autenticacion = (
        f"UID={usuario};"
        f"PWD={contrasena};"
    )

    cadena = (
        f"DRIVER={{{SQL_DRIVER}}};"
        f"SERVER={SQL_SERVER};"
        f"DATABASE={SQL_DATABASE};"
        f"{autenticacion}"
        "TrustServerCertificate=yes;"
    )
    print(f"Conectando con {SQL_SERVER}...", flush=True)
    return pyodbc.connect(cadena, timeout=8)


def ejecutar_consulta(conexion: pyodbc.Connection, consulta: str, parametros=None) -> pd.DataFrame:
    """Ejecuta una consulta y devuelve el resultado como DataFrame."""
    return pd.read_sql_query(consulta, conexion, params=parametros)


def main() -> None:
    try:
        print("[1/5] Iniciando proceso de consulta...", flush=True)
        with crear_conexion() as conexion:
            print(f"[2/5] Conexion correcta: {SQL_SERVER}/{SQL_DATABASE}", flush=True)
            print("[3/5] Consultando los ultimos registros...", flush=True)

            resumen = ejecutar_consulta(
                conexion,
                """
                SELECT TOP (20)
                    f.id_registro,
                    p.nombre_pais,
                    i.nombre_indicador,
                    f.anio,
                    f.valor_medido
                FROM fact_tecnologia AS f
                INNER JOIN dim_pais AS p ON p.id_pais = f.id_pais
                INNER JOIN dim_indicador AS i ON i.id_indicador = f.id_indicador
                ORDER BY f.anio DESC, p.nombre_pais, i.nombre_indicador;
                """,
            )
            print(f"Consulta completada: {len(resumen):,} registros recibidos.")
            print("Ultimos registros:")
            print(resumen.to_string(index=False))

            print("[4/5] Consultando la vista de redes...", flush=True)
            redes = ejecutar_consulta(conexion, "SELECT * FROM vw_analisis_redes;")
            print(f"\nRegistros en vw_analisis_redes: {len(redes):,}")

            print("Consultando la vista de ciberseguridad...", flush=True)
            ciberseguridad = ejecutar_consulta(
                conexion,
                "SELECT * FROM vw_analisis_ciberseguridad ORDER BY anio;",
            )
            print("\nEvolucion de ciberseguridad:")
            print(ciberseguridad.to_string(index=False))

            codigo_pais = os.getenv("SQL_COUNTRY", "COL")
            print(f"[5/5] Ejecutando historial del pais {codigo_pais}...", flush=True)
            historial = ejecutar_consulta(
                conexion,
                "EXEC dbo.sp_historial_tecnologico_pais @codigo_pais = ?;",
                [codigo_pais],
            )
            print(f"\nHistorial del pais {codigo_pais}:")
            print(historial.head(20).to_string(index=False))
            print("\nProceso terminado correctamente.", flush=True)

    except pyodbc.Error as error:
        print("No fue posible conectar o ejecutar la consulta.")
        print(error)
        print("Revisa SQL_SERVER, SQL_DATABASE, el driver ODBC y el servicio de SQL Server.")


if __name__ == "__main__":
    main()
