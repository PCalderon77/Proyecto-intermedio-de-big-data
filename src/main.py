from config import get_gcs_credentials, get_download_folder
from utils.gcs_utils import download_all_blobs_flat
from data.process_data import process_data
from data.upload_db import process_all_files
from data.gold_processing import run_gold_queries, plot_gold_results

def main():
    #**------------------------**
    # Esta parte del codigo descarga los archivos crudos (.csv) desde el bucket de Google Cloud Storage y los guarda en la carpeta bronze.
    #Instancio el bucket
    bucket_name = "datos_curso_big_data" 
    #Obtengo las credenciales de bucket
    credentials = get_gcs_credentials()
    #Obtengo la carpeta de descarga
    destination_folder = get_download_folder()
    
    #Descargo los archivos de bucket
    download_all_blobs_flat(bucket_name, destination_folder, credentials)

    #**-------------------------**
    csv_1 = "measurement_data.csv"
    csv_2 = "instrument_data.csv"
    csv_3 = "pollutant_data.csv"
    json1 = "status_instrument.json"
    #Procesar datos para la capa silver
    process_data(csv_1, csv_2, csv_3,json1)
    
    #Cargar todos los archivos limpios en la base de datos
    process_all_files()

    results = run_gold_queries()
    if results:
        plot_gold_results(results)

if __name__ == "__main__":
    main()