```
├── data/
│   ├── bronze/          # Capa de datos crudos (Raw data)
│   ├── gold/            # Capa de datos agregados/listos para consumo
│   └── silver/          # Capa de datos limpios y transformados
│
├── env/                 # Entorno virtual de Python
├── logs/                # Archivos de registro de la ejecución
│
├── src/
│   ├── data/
│   │   ├── gold_processing.py # Lógica de transformación a capa Gold
│   │   ├── process_data.py    # Lógica de transformación de Bronze a Silver
│   │   └── upload_db.py       # Lógica para subir datos a la base de datos
│   ├── utils/
│   │   ├── database.py        # Funciones para la conexión/interacción con la DB
│   │   ├── gcs_utils.py       # Funciones para interactuar con Google Cloud Storage
│   │   └── logger.py          # Configuración y manejo de logs
│   ├── config.py            # Gestión de configuraciones (variables/rutas)
│   └── main.py              # Punto de entrada principal del proyecto
│
├── .env                 # Variables de entorno
├── .gitignore           # Archivos a ignorar por Git
├── readme.md            # Documentación del proyecto
└── requirements.txt     # Dependencias de Python
```
