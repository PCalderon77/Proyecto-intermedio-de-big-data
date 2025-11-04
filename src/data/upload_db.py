#src/data/upload_db.py
from utils.logger import setup_logger
from pathlib import Path
from utils.database import get_engine
from datetime import datetime  # Importa la librería datetime
import pandas as pd

#Invoco el logger
logger = setup_logger()
# Obtiene el motor de la base de datos
engine = get_engine()

def load_parquet_to_postgres(file_path: Path):
    try:
        # Leer parquet
        df = pd.read_parquet(file_path)
        table_name = file_path.stem  # nombre de la tabla = nombre del archivo sin extensión

        logger.info(f"Cargando {file_path.name} en la tabla '{table_name}'...")

        # Guardar en Postgres
        df.to_sql(table_name, engine, if_exists="replace", index=False)

        logger.info(f"Tabla '{table_name}' cargada con éxito ({df.shape[0]} filas).")

    except Exception as e:
        logger.error(f"Error al cargar {file_path.name}: {e}")

def process_all_files():
    # Obtiene la fecha actual y la formatea de la misma manera que en process_data
    today_date = datetime.now().strftime('%Y-%m-%d')
    # --- Carpeta Silver ---
    silver_path = Path(f"data/silver/{today_date}")

    # Verifica si la carpeta con la fecha existe antes de buscar archivos
    if not silver_path.exists():
        logger.error(f"❌ La carpeta {silver_path} no fue encontrada. No hay archivos para cargar.")
        return
    
    for parquet_file in silver_path.glob("*.parquet"):
        load_parquet_to_postgres(parquet_file)