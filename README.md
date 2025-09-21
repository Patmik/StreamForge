# Project: StreamForge


StreamForge is a data engineering platform that orchestrates, processes, and analyzes data through scalable pipelines. Built with Apache Airflow, PostgreSQL, and custom ETL workflows, it enables seamless extraction, transformation, and loading of datasets.
Key features include:
* Orchestration – Airflow DAGs to manage complex data pipelines.
* ETL Framework – Modular Python components for extraction, transformation, and loading.
* Database Layer – SQL schemas and queries for structured storage and analysis.
* Analytics & Use Cases – street name correction, door-to-plot mapping, and anomaly detection.
* Web Interface – lightweight app to view DAG statuses and trigger pipelines manually.

StreamForge provides a unified environment for experimenting with data quality, anomaly detection, and spatial analytics, while serving as a practical playground for modern data engineering practices.

## Project Structure
```
Projekt_de_data_collector/
├── airflow/
│   └── DAG/  
│       ├── dag_pipeline_1.py 
│       └── dag_pipeline_2.py      
├── airflow-docker/
│     └── docker-compose.yaml    
├── data/
│   ├── notebooks/
│   │   ├── data_from_postgres/
│   │   │   ├── data1.csv
│   │   │   └── data2.csv
│   │   └── notebook.ipynb
│   └── *.csv        
├── db/
│   ├── queries/
│   │   └── query1.sql
│   └── schema/
│       ├── schema1.sql
│       └── schema2.sql
├── ETL/
│   └── common/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── extractor.py
│   │   ├── transform.py
│   │   └── load.py
│   └── pipeline_1.py
│   └── pipeline_2.py
├── WEB/
│   ├── app.js
│   ├── index.html
│   └── styles.css
└── README.md
```


## Folder Descriptions

1. **`airflow/DAG/`**  
   Contains Airflow DAGs used to orchestrate complex data pipelines.

2. **`airflow-docker/`**  
   Contains the `docker-compose.yaml` file used to create an Airflow environment.

3. **`data/`**  
   Contains `.csv` files as input data and also includes:
   - **`notebooks/`** — Jupyter notebooks for data analysis.
   - **`data_from_postgres/`** — output data from pipelines for further analysis.

4. **`db/`**  
   Contains all database-related SQL scripts.
   - **`queries/`** — SQL scripts for manipulating data.
   - **`schema/`** — SQL scripts defining table schemas.

5. **`ETL/`**  
   Contains the ETL pipelines used to load data into the external database.
   - **`common/`** — base classes for data extraction, transformation, and loading.

6. **`WEB/`**  
   Contains a simple web application to view DAG statuses and trigger DAGs manually.

---

### Additional Notes

- A standalone PostgreSQL server is used (not running in Docker).
- Airflow connects to this PostgreSQL instance using configured Airflow Connections.
- The ETL scripts use hooks to interact with the PostgreSQL database.


## Worthly ideas
1. **Street Name Correction**  
   Implements a dictionary-based approach to correct misspelled street names.  
   - Converts street names into vector embeddings  
   - Calculates cosine similarity to find the closest correct name  
   - Stores each misspelled–correct pair along with a similarity score

2. **Door-to-Plot Mapping**  
   Uses a ray casting algorithm to determine which land plot each building entrance (door) belongs to.

3. **Anomaly Detection in Sales Data**  
   Performs anomaly detection directly in SQL using linear regression:  
   - Calculates sales increments over time  
   - Flags anomalies when they fall outside a 2-sigma tolerance range





# Basic configuration
1) In StreamForge/airflow-docker/ create .env
```
AIRFLOW_IMAGE_NAME=apache/airflow:2.4.2
AIRFLOW_UID=50000
_PIP_ADDITIONAL_REQUIREMENTS=python-dotenv
PROJECT_PATH=your_path_to_project_folder
```
2) Install docker for windows

3) Turn on docker
docker-compose up -d
docker-compose down

4) Configure your Database server 

5) Connect your server via connections in AirFlow ("target_postgres" is default name in scripts which you will have to change if you choose diffrent name)

6) Change "target_postgres" to your server tag which you configured in a 4th point

