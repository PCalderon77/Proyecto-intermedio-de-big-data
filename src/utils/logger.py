import os
import logging
from datetime import datetime

#Configura un logger que:
# - Guarda logs en archivo diario (log_YYYY-MM-DD.txt)
# - Muestra logs por consola

def setup_logger(log_folder="logs"):
   
    # Crear carpeta de logs si no existe
    current_dir = os.path.dirname(os.path.abspath(__file__)) 
    project_root = os.path.dirname(os.path.dirname(current_dir)) 
    log_folder = os.path.join(project_root, log_folder)
    log_folder = os.path.abspath(log_folder)
    os.makedirs(log_folder, exist_ok=True)

    # Nombre del archivo diario
    today = datetime.now().strftime("%Y-%m-%d")
    log_file = os.path.join(log_folder, f"log_{today}.txt")

    # Configurar logger
    logger = logging.getLogger("GCSLogger")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        # Handler para archivo
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(logging.INFO)
        formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s",
                                      datefmt="%Y-%m-%d %H:%M:%S")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

        # Handler para consola
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

        logger.info("=== Logger iniciado ===")
  
    return logger
