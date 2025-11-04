# database.py
from sqlalchemy import create_engine
from config import DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, DB_NAME
from utils.logger import setup_logger
#Invoco el logger
logger = setup_logger()


#Crea y retorna un objeto de motor de SQLAlchemy.
def get_engine():
    
    try:
        logger.info("Iniciando conexion a la bae de datos")
        connection_string = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
        engine = create_engine(connection_string)
        logger.info("Conexion exitosa")
        return engine
    except Exception as e:
        logger.error(f"Error al crear el motor de base de datos: {e}")
        return None