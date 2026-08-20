-- Creación de la base de datos
CREATE DATABASE Proyecto_BigData;
USE Proyecto_BigData;


-- ==========================================
-- FASE 1: CREACIÓN DE TABLAS DIMENSIONALES
-- ==========================================

-- Tabla 1: Categorías (Elimina dependencias transitivas)
CREATE TABLE dim_categoria (
    id_categoria INT PRIMARY KEY,
    nombre_categoria VARCHAR(100) NOT NULL
);

-- Tabla 2: Países
CREATE TABLE dim_pais (
    id_pais VARCHAR(10) PRIMARY KEY,
    nombre_pais VARCHAR(100) NOT NULL
);

-- Tabla 3: Indicadores (Conectada a la categoría)
CREATE TABLE dim_indicador (
    id_indicador VARCHAR(50) PRIMARY KEY,
    nombre_indicador VARCHAR(200) NOT NULL,
    id_categoria INT NOT NULL,
    
    -- Definición de clave foránea
    CONSTRAINT fk_categoria FOREIGN KEY (id_categoria) REFERENCES dim_categoria(id_categoria)
);

-- ==========================================
-- FASE 2: CREACIÓN DE LA TABLA DE HECHOS
-- ==========================================

-- Tabla 4: Hechos Tecnológicos (Tabla principal)
CREATE TABLE fact_tecnologia (
    id_registro INT IDENTITY(1,1) PRIMARY KEY,
    id_pais VARCHAR(10) NOT NULL,
    id_indicador VARCHAR(50) NOT NULL,
    anio INT NOT NULL,
    valor_medido DECIMAL(18,4) NOT NULL,
    
    -- Definición de claves foráneas
    CONSTRAINT fk_pais FOREIGN KEY (id_pais) REFERENCES dim_pais(id_pais),
    CONSTRAINT fk_indicador FOREIGN KEY (id_indicador) REFERENCES dim_indicador(id_indicador)
);



-- ==========================================
-- FASE 3: OPTIMIZACIÓN CON ÍNDICES (Mínimo 3)
-- ==========================================
-- Índice para agilizar las búsquedas temporales
CREATE NONCLUSTERED INDEX idx_anio ON fact_tecnologia(anio);

-- Índice compuesto para acelerar cruces de país e indicador
CREATE NONCLUSTERED INDEX idx_pais_indicador ON fact_tecnologia(id_pais, id_indicador);

-- Índice para consultas sobre los valores más altos o bajos
CREATE NONCLUSTERED INDEX idx_valor ON fact_tecnologia(valor_medido);
GO

-- ==========================================
-- FASE 4: VISTAS ANALÍTICAS (Mínimo 2)
-- ==========================================

-- Vista 1: Resumen de Conectividad y Redes por Año
CREATE VIEW vw_analisis_redes AS
SELECT 
    p.nombre_pais,
    i.nombre_indicador,
    f.anio,
    f.valor_medido
FROM fact_tecnologia f
INNER JOIN dim_pais p ON f.id_pais = p.id_pais
INNER JOIN dim_indicador i ON f.id_indicador = i.id_indicador
INNER JOIN dim_categoria c ON i.id_categoria = c.id_categoria
WHERE c.nombre_categoria = 'Redes';
GO

-- Vista 2: Evolución Global de Ciberseguridad
CREATE VIEW vw_analisis_ciberseguridad AS
SELECT 
    f.anio,
    SUM(f.valor_medido) AS total_servidores_seguros
FROM fact_tecnologia f
INNER JOIN dim_indicador i ON f.id_indicador = i.id_indicador
WHERE i.id_indicador = 'WB_WDI_IT_NET_SECR_P6'
GROUP BY f.anio;
GO

-- ==========================================
-- FASE 5: PROCEDIMIENTO ALMACENADO (Mínimo 1)
-- ==========================================

-- SP para consultar todo el historial tecnológico de un país específico
CREATE PROCEDURE sp_historial_tecnologico_pais
    @codigo_pais VARCHAR(10)
AS
BEGIN
    SET NOCOUNT ON;
    
    SELECT 
        i.nombre_indicador,
        f.anio,
        f.valor_medido
    FROM fact_tecnologia f
    INNER JOIN dim_indicador i ON f.id_indicador = i.id_indicador
    WHERE f.id_pais = @codigo_pais
    ORDER BY i.nombre_indicador, f.anio ASC;
END;
GO