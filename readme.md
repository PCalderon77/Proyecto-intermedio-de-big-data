```
Estructura de Carpetas
├── data/
│   ├── bronze/       # Capa de datos crudos
│   │   ├── measurement_data.csv 
│   │   ├── instrument_data.csv
│   │   └── pollutant_data.csv
│   │
│   ├── silver/       # Capa de datos limpios y enriquecidos
│   │   ├── processed_measurements.csv  
│   │   └── processed_instruments.csv
│   │
│   └── gold/         # Capa de datos agregados y de consumo
│       └── final_data_for_analysis.csv
│
│
│── src/
│   ├── data/
│   │   ├── ingest_data.py          # Script para mover de GCS a bronze
│   │   ├── process_data.py         # Script para limpiar de bronze a silver
│   │   └── create_gold_layer.py    # Script para crear la capa gold
│   │
│   ├──main.py
|   └──config.py
|
|
├──.env
└── README.md
```
