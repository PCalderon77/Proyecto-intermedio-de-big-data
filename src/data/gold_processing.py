# src/data/gold_processing.py
from utils.database import get_engine
from utils.logger import setup_logger
from sqlalchemy import text
import pandas as pd
import matplotlib.pyplot as plt
logger = setup_logger()

def run_gold_queries():
    """Ejecuta las consultas de la capa Gold directamente desde las tablas silver"""
    try:
        engine = get_engine()
        if engine is None:
            return None

        results = {}

        with engine.connect() as conn:

            # Q1: Promedio diario de SO2
            logger.info("Q1: Promedio diario de SO2 (promedio de estación)")
            q1 = text("""
                SELECT
                    t."Station code",
                    ROUND(AVG(daily_avg)::numeric, 5) AS station_avg
                FROM (
                    SELECT
                        m."Station code",
                        m."Año",
                        m."Mes",
                        m."Dia",
                        -- Only include SO2 values that are greater than or equal to 0
                        AVG(CASE WHEN m."SO2" >= 0 THEN m."SO2" ELSE NULL END) AS daily_avg
                    FROM measurement_clean m
                    GROUP BY m."Station code", m."Año", m."Mes", m."Dia"
                ) t
                GROUP BY t."Station code";    
            """)
            results["Q1"] = pd.read_sql(q1, conn)

            # Q2: Promedio de CO por temporada en estación 209
            logger.info("Q2: Promedio de CO por temporada (estación 209)")
            q2 = text("""
                SELECT
                    CASE
                        WHEN m."Mes" IN (12, 1, 2) THEN 'Winter'
                        WHEN m."Mes" IN (3, 4, 5) THEN 'Spring'
                        WHEN m."Mes" IN (6, 7, 8) THEN 'Summer'
                        WHEN m."Mes" IN (9, 10, 11) THEN 'Autumn'
                    END AS season,
                    ROUND(AVG(m."CO")::numeric, 5) AS avg_co
                FROM measurement_clean m
                WHERE m."Station code" = '209'
                GROUP BY season
                ORDER BY season;
            """)
            results["Q2"] = pd.read_sql(q2, conn)
            

            # Q3: Hora con mayor variabilidad para O3
            logger.info("Q3: Hora con mayor desviación estándar (O3)")
            q3 = text("""
                SELECT
                    m."Hora",
                    ROUND(STDDEV(m."O3")::numeric, 5) AS variability
                FROM measurement_clean m
                GROUP BY m."Hora"
                ORDER BY variability DESC;
            """)
            results["Q3"] = pd.read_sql(q3, conn)


            # Q4: Estación con más registros "Abnormal data"
            logger.info("Q4: Estación con más datos anormales")
            q4 = text("""
                SELECT
                    i."Station code",
                    COUNT(*) AS abnormal_count
                FROM instrument_enriched i
                WHERE i."status_instrument" = 'Abnormal data'
                GROUP BY i."Station code"
                ORDER BY abnormal_count DESC
                LIMIT 1;
            """)
            results["Q4"] = pd.read_sql(q4, conn)

            # Q5: Estación con más registros "not normal"
            logger.info("Q5: Estación con más registros no normales")
            q5 = text("""
                SELECT
                    i."Station code",
                    COUNT(*) AS not_normal_count
                FROM instrument_enriched i
                WHERE i."status_instrument" <> 'Normal'
                GROUP BY i."Station code"
                ORDER BY not_normal_count DESC
                LIMIT 1;
            """)
            results["Q5"] = pd.read_sql(q5, conn)

            # Q6: Conteo de categorías de calidad para PM2.5
            logger.info("Q6: Conteo de categorías de calidad (PM2.5)")
            q6 = text("""
                SELECT
                    m."Station code",
                    CASE
                        WHEN m."PM2.5" <= p."Good" THEN 'Good'
                        WHEN m."PM2.5" <= p."Normal" THEN 'Normal'
                        WHEN m."PM2.5" <= p."Bad" THEN 'Bad'
                        ELSE 'Very bad'
                    END AS quality_category,
                    COUNT(*) AS records
                FROM measurement_clean m
                JOIN pollutant_clean p
                    ON p."Item code" = 8
                GROUP BY m."Station code", quality_category
                ORDER BY m."Station code", quality_category;
            """)
            results["Q6"] = pd.read_sql(q6, conn)
            

        logger.info("Consultas ejecutadas correctamente.")
        return results

    except Exception as e:
        logger.error(f"Error al ejecutar consultas Gold: {e}")
        return None

def plot_gold_results(results):
    # Q1: Promedio SO2 por estación
    if "Q1" in results:
        df = results["Q1"]
        df.plot(kind="bar", x="Station code", y="station_avg", legend=False)
        plt.title("Promedio diario de SO2 por estación")
        plt.ylabel("Concentración promedio")
        plt.show()

    # Q2: Variación estacional de CO (estación 209)
    if "Q2" in results:
        df = results["Q2"]
        df.plot(kind="bar", x="season", y="avg_co", legend=False, color="orange")
        plt.title("Promedio de CO por temporada (Estación 209)")
        plt.ylabel("Concentración promedio")
        plt.show()

    # Q3: Hora con mayor variabilidad de O3
    if "Q3" in results:
        df = results["Q3"].copy()  # evitar modificar el original
    
        # Convertir datetime.time a string legible
        df["Hora_str"] = df["Hora"].apply(lambda t: t.strftime("%H:%M"))
    
        plt.bar(df["Hora_str"], df["variability"], color="green")
        plt.title("Hora con mayor variabilidad de O3")
        plt.xlabel("Hora")
        plt.ylabel("Desviación estándar")
        plt.xticks(rotation=45)  # rotar etiquetas para mejor lectura
        plt.show()
    
    # Q4: Estación con más registros "Abnormal data"
    if "Q4" in results:
        axes = plt.subplots(1, 2, figsize=(10, 4))

        results["Q4"].plot(kind="bar", x="Station code", y="abnormal_count",
                           ax=axes[0], legend=False, color="red")
        axes[0].set_title("Estación con más 'Abnormal data'")
        plt.tight_layout()
        plt.show()

    # Q4 y Q5: Estaciones con más registros problemáticos
    if "Q5" in results:
        axes = plt.subplots(1, 2, figsize=(10, 4))

        results["Q5"].plot(kind="bar", x="Station code", y="not_normal_count",
                           ax=axes[1], legend=False, color="purple")
        axes[1].set_title("Estación con más 'Not normal'")

        plt.tight_layout()
        plt.show()

    # Q6: Conteo de categorías para PM2.5
    if "Q6" in results:
        df = results["Q6"]
        pivot = df.pivot(index="Station code", columns="quality_category", values="records").fillna(0)
        pivot.plot(kind="bar", stacked=True)
        plt.title("Distribución de categorías de calidad (PM2.5)")
        plt.ylabel("Cantidad de registros")
        plt.show()