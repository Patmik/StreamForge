from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime


def create_tables():
    script_path = "/opt/airflow/db/schema/table_creation.py"
    scope = {"__file__": script_path}
    exec(open(script_path).read(), scope)
    scope["main"]()


default_args = {
    'owner': 'patmik',
    'retries': 5,
    'start_date': datetime(2024, 6, 1),
}

with DAG(
    dag_id='create_tables',
    default_args=default_args,
    schedule_interval='@daily',
    catchup=False,
) as dag:
    
    create_tables_task = PythonOperator(
        task_id='create_tables',
        python_callable=create_tables
    )
