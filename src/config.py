import os
import base64
import json
from dotenv import load_dotenv
from google.oauth2 import service_account
from utils.logger import setup_logger

#Invoco el logger
logger = setup_logger()

# Cargar variables de entorno
load_dotenv()

# Obtén las credenciales de las variables de entorno
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")

#Funcion para obtener las credenciales encriptadas en el archivo.env
def get_gcs_credentials():
    try:
        credentials_b64 = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        credentials_json = json.loads(base64.b64decode(credentials_b64))
        if credentials_b64 is None:
            raise ValueError("La variable de entorno GOOGLE_APPLICATION_CREDENTIALS no está definida.")
        logger.info("Credenciales cargadas correctamente.")
        return service_account.Credentials.from_service_account_info(credentials_json)
    except Exception as e:
        logger.error(f"No se pudieron cargar las credenciales: {e}")
        exit(1)

#Funcion para obtener la ruta de la carpeta de descarga.
def get_download_folder():
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))  # ruta actual
        destination_folder = os.path.join(current_dir, "..", "data/bronze")
        destination_folder = os.path.abspath(destination_folder)
        if not os.path.exists(destination_folder):
            os.makedirs(destination_folder)
        return destination_folder
    except PermissionError:
        print("Error: No tienes permisos para crear la carpeta de descarga.")
        return None

