from google.cloud import storage
import os
from .logger import setup_logger

#Invoco el logger
logger = setup_logger()

#Descarga todos los archivos del bucket a una carpeta local, pero no sobrescribe archivos que ya existen.
def download_all_blobs_flat(bucket_name, destination_folder, credentials):
    try:
        storage_client = storage.Client(credentials=credentials)
        bucket = storage_client.bucket(bucket_name)
        blobs = bucket.list_blobs()
        logger.info(f"Conectado al bucket: {bucket_name}")
    except Exception as e:
        logger.error(f"No se pudo acceder al bucket {bucket_name}: {e}")
        return

    for blob in blobs:
        file_name = os.path.basename(blob.name)
        file_path = os.path.join(destination_folder, file_name)
        

        if os.path.exists(file_path):
            logger.info(f"{file_name} ya existe, se omite.")
            continue
        
        try:
            blob.download_to_filename(file_path)
            logger.info(f"Descargado {blob.name} → {file_path}")
        except Exception as e:
            logger.error(f"No se pudo descargar {blob.name}: {e}")
