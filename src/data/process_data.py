from utils.logger import setup_logger
from pathlib import Path
import pandas as pd
from datetime import datetime
#Invoco el logger
logger = setup_logger()


# Proceso los datasets crudos y los guarda los datos limpios en la capa silver.

def process_data(csv_1, csv_2, csv_3,json1):
    
    logger.info("Iniciando el procesamiento de datos para la capa Silver...")

    # Define las rutas de las carpetas
    bronze_path = Path('./data/bronze')
    silver_path = Path('./data/silver')
    silver_path.mkdir(exist_ok=True)
    # Obtiene la fecha actual y la formatea como una cadena (por ejemplo, '2025-09-03')
    today_date = datetime.now().strftime('%Y-%m-%d')
    # Combina la ruta base con la fecha para crear la ruta completa
    silver_date_path = silver_path / today_date
    
    # Crea la carpeta con la fecha del dia en la carpeta silver
    silver_date_path.mkdir(exist_ok=True)
    try:
        # Paso 1: Cargar los datasets crudos en dataframes
        logger.info("Cargando datasets desde la capa Bronze...")
        measurement_df = pd.read_csv(bronze_path / csv_1)
        instrument_df = pd.read_csv(bronze_path / csv_2)
        pollutant_df = pd.read_csv(bronze_path / csv_3)
        status_instrument_df = pd.read_json(bronze_path / json1, orient='index')
        
        #Regitrar los tamaños de los dataset
        logger.info("Datasets cargados. Dimensiones: ")
        logger.info(f"  - Mediciones: {measurement_df.shape}")
        logger.info(f"  - Instrumentos: {instrument_df.shape}")
        logger.info(f"  - Contaminantes: {pollutant_df.shape}")
        logger.info(f"  - Estado de instrumentos: {status_instrument_df.shape}")


        # Paso 2: Limpiar y enriquecer los datos
        logger.info("Limpiando y enriqueciendo los datos...")
        measurement_clean_df=clean_measurement(measurement_df)
        status_instrument_clean_df=clean_status_instrument(status_instrument_df)
        instrument_clean_df=clean_instrument(instrument_df)
        pollutant_clean_df=clean_pollutan(pollutant_df)
        instrument_enriched_df=rich_instruments(instrument_clean_df, status_instrument_clean_df)


        #Paso 3: Guardar los archivos limpios con formato parquet en silver
        logger.info("Guardando DataFrames procesados en la capa Silver")
        
        #Los siguientes dataframes los guardo por trazabilidad pero no los usare ya que usare instrument_enriched_df
        #status_instrument_clean_df.to_parquet(silver_date_path / 'status_instrument_clean.parquet', index=False)
        #instrument_clean_df.to_parquet(silver_date_path / 'instrument_clean.parquet', index=False)

        instrument_enriched_df.to_parquet(silver_date_path / 'instrument_enriched.parquet', index=False)
        measurement_clean_df.to_parquet(silver_date_path / 'measurement_clean.parquet', index=False)
        pollutant_clean_df.to_parquet(silver_date_path / 'pollutant_clean.parquet', index=False)
        
        

        logger.info("Procesamiento de datos completado. Archivos guardados en 'data/silver'.")

    except FileNotFoundError as e:
        logger.error(f"Error: Archivo no encontrado. Asegúrate de que los archivos estén en la carpeta 'data/bronze'. Detalle: {e}")
    except Exception as e:
        logger.error(f"Ocurrió un error inesperado durante el procesamiento: {e}")


#Funciones de limpieza
def clean_measurement(measurement):
    # Convertir 'Measurement date' a formato de fecha y hora
    measurement["Measurement date"] = pd.to_datetime(measurement["Measurement date"], errors="coerce")
    #Creo columnas nuevas con los datos importate de la fecha y la hora
    measurement['Año'] = measurement['Measurement date'].dt.year
    measurement['Mes'] = measurement['Measurement date'].dt.month
    measurement['Dia'] = measurement['Measurement date'].dt.day
    measurement['Hora'] = measurement['Measurement date'].dt.time
    #Eliminar duplicados
    measurement = measurement.drop_duplicates()
    #Elimino la columna measurement date
    measurement = measurement.drop(columns=['Measurement date'])
    return measurement
    
def clean_status_instrument(json):
    # Renombro la columna y el indice
    json.reset_index(inplace=True)
    json.columns = ['Instrument status', 'status_instrument']
    json['Instrument status'] = json['Instrument status'].astype(int)
    return json


def clean_instrument(instrument):
    # Convertir 'Measurement date' a formato de fecha y hora
    instrument["Measurement date"] = pd.to_datetime(instrument["Measurement date"], errors="coerce")
    #Creo columnas nuevas con los datos importate de la fecha y la hora
    instrument['Año'] = instrument['Measurement date'].dt.year
    instrument['Mes'] = instrument['Measurement date'].dt.month
    instrument['Dia'] = instrument['Measurement date'].dt.day
    instrument['Hora'] = instrument['Measurement date'].dt.time
    #Elimino duplicados
    instrument = instrument.drop_duplicates()
    #Elimino la columna measurement date
    instrument = instrument.drop(columns=['Measurement date'])
    return instrument

#Crear funcion para pasar de ug/m3 a ppm (ejemplo de ppm mg/L o ug/ml)
def clean_pollutan(pollunt):
    # Convierte las columnas a numéricas
    numeric_cols = ["Good", "Normal", "Bad", "Very bad"]
    pollunt[numeric_cols] = pollunt[numeric_cols].apply(pd.to_numeric, errors="coerce")
    # Crea la máscara para encontrar la fila
    mask = pollunt['Unit of measurement'].str.lower() == 'mircrogram/m3'
    
    # Multiplica los valores por sus respectivos factores y asigna el valor correspondiente para pasar de ug/m3 a ppm
    FACTOR_UGM3_TO_PPM = 1e-6
    pollunt.loc[mask, ['Good', 'Normal', 'Bad','Very bad']] *= FACTOR_UGM3_TO_PPM

    # Verifica si la columna 'Unit of measurement' contiene algun valor 'Mircrogram/m3'
    if any(value.lower() == "mircrogram/m3" for value in pollunt['Unit of measurement']):
        pollunt['Unit of measurement'] = pollunt['Unit of measurement'].replace('Mircrogram/m3', 'ppm')
    
    return pollunt

#Funciones de enrequecimiento
def rich_instruments(instrument, status_instrument):
    #Unir DataFrames en la columna 'Instrument status' 
    instrument_enriched = pd.merge(instrument, status_instrument, on='Instrument status', how='left')
    # Eliminar la columna 'Instrument status'
    instrument_enriched = instrument_enriched.drop(columns=[ 'Instrument status'])
    return instrument_enriched