from flask import Flask, render_template, jsonify, request
import pandas as pd
import pyodbc
import os
import numpy as np
from sklearn.linear_model import LinearRegression

app = Flask(__name__)

# Configuracion de BD
SQL_SERVER = os.getenv("SQL_SERVER", "JUNIOR-D21")
SQL_DATABASE = os.getenv("SQL_DATABASE", "Proyecto_BigData")
SQL_DRIVER = os.getenv("SQL_DRIVER", "ODBC Driver 18 for SQL Server")
CSV_FALLBACK = "Datos_Tecnologia_Limpios.csv"

def obtener_datos(consulta_sql):
    try:
        cadena = (
            f"DRIVER={{{SQL_DRIVER}}};SERVER={SQL_SERVER};DATABASE={SQL_DATABASE};"
            "UID=sa;PWD=123456789;TrustServerCertificate=yes;"
        )
        conexion = pyodbc.connect(cadena, timeout=3)
        df = pd.read_sql_query(consulta_sql, conexion)
        conexion.close()
        return df
    except Exception as e:
        df = pd.read_csv(CSV_FALLBACK)
        return df

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/mapa_mundi')
def api_mapa_mundi():
    q = """
    SELECT f.id_pais as REF_AREA, f.valor_medido as OBS_VALUE, f.id_indicador as INDICATOR, f.anio as TIME_PERIOD, p.nombre_pais as COUNTRY_NAME
    FROM fact_tecnologia f
    JOIN dim_pais p ON f.id_pais = p.id_pais
    WHERE f.id_indicador IN ('WB_WDI_IT_NET_USER_ZS', 'WB_WDI_IT_NET_SECR_P6', 'WB_WDI_IT_NET_BBND_P2')
    """
    df = obtener_datos(q)
    
    if 'TIME_PERIOD' not in df.columns:
        df = df[df['INDICATOR'].isin(['WB_WDI_IT_NET_USER_ZS', 'WB_WDI_IT_NET_SECR_P6', 'WB_WDI_IT_NET_BBND_P2'])]
        df['COUNTRY_NAME'] = df['REF_AREA_LABEL']
    
    idx = df.groupby(['REF_AREA', 'INDICATOR'])['TIME_PERIOD'].transform(max) == df['TIME_PERIOD']
    df = df[idx]

    mapas = {
        "conectividad": [["País", "Usuarios de Internet (%)"]],
        "ciberseguridad": [["País", "Servidores Seguros (por 1M hab.)"]],
        "infraestructura": [["País", "Banda Ancha Fija (Suscripciones por 100 hab.)"]]
    }
    
    for _, row in df.iterrows():
        pais = row['COUNTRY_NAME'] 
        valor = round(float(row['OBS_VALUE']), 2)
        if row['INDICATOR'] == 'WB_WDI_IT_NET_USER_ZS':
            mapas["conectividad"].append([pais, valor])
        elif row['INDICATOR'] == 'WB_WDI_IT_NET_SECR_P6':
            mapas["ciberseguridad"].append([pais, valor])
        elif row['INDICATOR'] == 'WB_WDI_IT_NET_BBND_P2':
            mapas["infraestructura"].append([pais, valor])
            
    return jsonify(mapas)

@app.route('/api/paises')
def api_paises():
    df = obtener_datos("SELECT DISTINCT id_pais, p.nombre_pais FROM fact_tecnologia f JOIN dim_pais p ON f.id_pais = p.id_pais")
    if 'nombre_pais' not in df.columns:
        paises = df[['REF_AREA', 'REF_AREA_LABEL']].drop_duplicates().sort_values('REF_AREA_LABEL')
        return jsonify(paises.rename(columns={"REF_AREA": "id", "REF_AREA_LABEL": "nombre"}).to_dict('records'))
    else:
        return jsonify(df.rename(columns={"id_pais": "id", "nombre_pais": "nombre"}).to_dict('records'))

@app.route('/api/datos_pais/<codigo>')
def api_datos_pais(codigo):
    if codigo == 'GLOBAL':
        df = obtener_datos("SELECT anio, id_indicador, AVG(valor_medido) as valor_medido FROM fact_tecnologia GROUP BY anio, id_indicador ORDER BY anio")
        if 'anio' not in df.columns:
            df = df.groupby(['TIME_PERIOD', 'INDICATOR'])['OBS_VALUE'].mean().reset_index()
            df = df.rename(columns={"TIME_PERIOD": "anio", "INDICATOR": "id_indicador", "OBS_VALUE": "valor_medido"})
    else:
        df = obtener_datos(f"SELECT anio, id_indicador, valor_medido FROM fact_tecnologia WHERE id_pais='{codigo}' ORDER BY anio")
        if 'anio' not in df.columns:
            df = df[df['REF_AREA'] == codigo]
            df = df.rename(columns={"TIME_PERIOD": "anio", "INDICATOR": "id_indicador", "OBS_VALUE": "valor_medido"})
    
    anios = sorted(df['anio'].unique().tolist())
    internet, celular, banda_ancha, ciberseguridad = [], [], [], []
    
    for anio in anios:
        v_int = df[(df['anio'] == anio) & (df['id_indicador'] == 'WB_WDI_IT_NET_USER_ZS')]['valor_medido']
        v_cel = df[(df['anio'] == anio) & (df['id_indicador'] == 'WB_WDI_IT_CEL_SETS_P2')]['valor_medido']
        v_bb = df[(df['anio'] == anio) & (df['id_indicador'] == 'WB_WDI_IT_NET_BBND_P2')]['valor_medido']
        v_sec = df[(df['anio'] == anio) & (df['id_indicador'] == 'WB_WDI_IT_NET_SECR_P6')]['valor_medido']
        
        internet.append(round(v_int.iloc[0], 2) if not v_int.empty else None)
        celular.append(round(v_cel.iloc[0], 2) if not v_cel.empty else None)
        banda_ancha.append(round(v_bb.iloc[0], 2) if not v_bb.empty else None)
        ciberseguridad.append(round(v_sec.iloc[0], 2) if not v_sec.empty else None)

    return jsonify({
        "anios": anios,
        "internet": internet,
        "celular": celular,
        "banda_ancha": banda_ancha,
        "ciberseguridad": ciberseguridad
    })

@app.route('/api/prediccion')
def api_prediccion():
    pais = request.args.get('pais', 'GLOBAL')
    indicador = request.args.get('indicador', 'WB_WDI_IT_NET_USER_ZS')
    
    if pais == 'GLOBAL':
        q = f"SELECT anio as TIME_PERIOD, AVG(valor_medido) as OBS_VALUE FROM fact_tecnologia WHERE id_indicador='{indicador}' GROUP BY anio"
    else:
        q = f"SELECT anio as TIME_PERIOD, valor_medido as OBS_VALUE FROM fact_tecnologia WHERE id_indicador='{indicador}' AND id_pais='{pais}'"
        
    df = obtener_datos(q)
    
    if 'OBS_VALUE' not in df.columns: # fallback csv
        if pais == 'GLOBAL':
            df = df[df['INDICATOR'] == indicador].groupby('TIME_PERIOD')['OBS_VALUE'].mean().reset_index()
        else:
            df = df[(df['INDICATOR'] == indicador) & (df['REF_AREA'] == pais)][['TIME_PERIOD', 'OBS_VALUE']]
    
    df = df[df['TIME_PERIOD'] >= 2000].sort_values('TIME_PERIOD').dropna()
    
    if len(df) < 3:
        return jsonify({"error": "No hay suficientes datos"}), 400
        
    X = df[['TIME_PERIOD']]
    y = df['OBS_VALUE']
    
    # Polynomial Regression (Grado 2 para capturar la curva 'S' o aplanamiento)
    from sklearn.preprocessing import PolynomialFeatures
    from sklearn.linear_model import LinearRegression
    import numpy as np
    
    poly = PolynomialFeatures(degree=2)
    X_poly = poly.fit_transform(X)
    
    modelo = LinearRegression()
    modelo.fit(X_poly, y)
    
    # Coeficientes: Y = c + bX + aX^2
    c = modelo.intercept_
    b = modelo.coef_[1]
    a = modelo.coef_[2]
    
    y_pred_hist = modelo.predict(X_poly).tolist()
    X_futuro = pd.DataFrame({'TIME_PERIOD': [2026, 2027, 2028, 2029, 2030]})
    X_futuro_poly = poly.transform(X_futuro)
    y_pred_futuro = modelo.predict(X_futuro_poly).tolist()
    
    if indicador == 'WB_WDI_IT_NET_USER_ZS':
        y_pred_futuro = [min(v, 100) for v in y_pred_futuro]
        
    # Tendencia en el punto final
    derivada = 2 * a * 2030 + b
    tendencia_str = "CRECIENTE" if derivada > 0 else "DECRECIENTE"
    
    nombres_indicador = {
        'WB_WDI_IT_NET_USER_ZS': 'Usuarios de Internet (%)',
        'WB_WDI_IT_NET_SECR_P6': 'Servidores Seguros (por millón)',
        'WB_WDI_IT_NET_BBND_P2': 'Banda Ancha Fija (por 100 habs.)'
    }
    
    ecuacion_str = f"Y = {a:+.4f}X² {b:+.2f}X {c:+.2f}"
    
    return jsonify({
        "historico": {
            "x": X['TIME_PERIOD'].tolist(),
            "y": [round(val, 2) for val in y.tolist()],
            "y_pred": [round(val, 2) for val in y_pred_hist]
        },
        "futuro": {
            "x": X_futuro['TIME_PERIOD'].tolist(),
            "y_pred": [round(v, 2) for v in y_pred_futuro]
        },
        "modelo": {
            "ecuacion": ecuacion_str,
            "pendiente": round(derivada, 2),
            "tendencia": tendencia_str,
            "interpretacion": f"La IA (Polinómica) detecta curva. Crecimiento marginal final: {derivada:.2f} pts/año.",
            "variable_x": "Tiempo (Año)",
            "variable_y": nombres_indicador.get(indicador, "Valor")
        }
    })

# ================= APIS PARA RESPONDER PREGUNTAS (ANALISIS GLOBAL) =================

@app.route('/api/analisis/ranking')
def api_analisis_ranking():
    """ Devuelve el Top 10 o Peores 10 de un indicador en el último año disponible """
    indicador = request.args.get('indicador', 'WB_WDI_IT_NET_USER_ZS')
    orden = request.args.get('orden', 'DESC') # DESC para top 10, ASC para peores 10
    
    q = f"""
    SELECT f.id_pais as REF_AREA, f.valor_medido as OBS_VALUE, p.nombre_pais as COUNTRY_NAME, f.anio as TIME_PERIOD
    FROM fact_tecnologia f
    JOIN dim_pais p ON f.id_pais = p.id_pais
    WHERE f.id_indicador = '{indicador}'
    """
    df = obtener_datos(q)
    if 'TIME_PERIOD' not in df.columns:
        df = df[df['INDICATOR'] == indicador]
        df['COUNTRY_NAME'] = df['REF_AREA_LABEL']
        
    # Obtener ultimo anio por pais
    idx = df.groupby('REF_AREA')['TIME_PERIOD'].transform(max) == df['TIME_PERIOD']
    df = df[idx]
    
    # Excluir agregaciones globales o regionales (para que solo salgan paises reales)
    # Una heuristica rapida es que si el id tiene 3 letras, es pais u organizacion, pero evitamos los tipicos nulos
    df = df.dropna(subset=['OBS_VALUE'])
    
    if orden == 'DESC':
        df = df.sort_values(by='OBS_VALUE', ascending=False).head(10)
    else:
        df = df.sort_values(by='OBS_VALUE', ascending=True).head(10)
        
    return jsonify({
        "paises": df['COUNTRY_NAME'].tolist(),
        "valores": [round(v, 2) for v in df['OBS_VALUE'].tolist()]
    })

@app.route('/api/analisis/correlacion')
def api_analisis_correlacion():
    """ Relacion entre Banda Ancha e Internet para todos los paises en el año mas reciente comun """
    q1 = "SELECT id_pais as REF_AREA, valor_medido as INTERNET, anio as TIME_PERIOD FROM fact_tecnologia WHERE id_indicador='WB_WDI_IT_NET_USER_ZS'"
    q2 = "SELECT id_pais as REF_AREA, valor_medido as BANDA, anio as TIME_PERIOD FROM fact_tecnologia WHERE id_indicador='WB_WDI_IT_NET_BBND_P2'"
    
    df1 = obtener_datos(q1)
    df2 = obtener_datos(q2)
    
    if 'TIME_PERIOD' not in df1.columns:
        df1 = df1[df1['INDICATOR'] == 'WB_WDI_IT_NET_USER_ZS'][['REF_AREA', 'OBS_VALUE', 'TIME_PERIOD']].rename(columns={'OBS_VALUE':'INTERNET'})
        df2 = df2[df2['INDICATOR'] == 'WB_WDI_IT_NET_BBND_P2'][['REF_AREA', 'OBS_VALUE', 'TIME_PERIOD']].rename(columns={'OBS_VALUE':'BANDA'})
        
    df = pd.merge(df1, df2, on=['REF_AREA', 'TIME_PERIOD'])
    # Tomar el ano mas reciente para cada pais
    idx = df.groupby('REF_AREA')['TIME_PERIOD'].transform(max) == df['TIME_PERIOD']
    df = df[idx].dropna()
    
    data_scatter = [{"x": round(row['BANDA'], 2), "y": round(row['INTERNET'], 2)} for _, row in df.iterrows()]
    
    return jsonify({"scatter_data": data_scatter})

if __name__ == '__main__':
    print("Iniciando Dashboard V5 en http://localhost:5000 ...")
    app.run(debug=True, port=5000)
