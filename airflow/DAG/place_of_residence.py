from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.sensors.external_task import ExternalTaskSensor
from datetime import datetime
from airflow.providers.postgres.operators.postgres import PostgresOperator



def street_names_pipeline():
    script_path = "/opt/airflow/data-pipeline/street_names_pipeline.py"
    scope = {"__file__": script_path}
    exec(open(script_path).read(), scope)
    scope["main"]()

def doors_pipeline():
    script_path = "/opt/airflow/data-pipeline/doors_pipeline.py"
    scope = {"__file__": script_path}
    exec(open(script_path).read(), scope)
    scope["main"]()

def plots_pipeline():
    script_path = "/opt/airflow/data-pipeline/plots_pipeline.py"
    scope = {"__file__": script_path}
    exec(open(script_path).read(), scope)
    scope["main"]()

def person_address_pipeline():
    script_path = "/opt/airflow/data-pipeline/person_address_pipeline.py"
    scope = {"__file__": script_path}
    exec(open(script_path).read(), scope)
    scope["main"]()



    

default_args = {
    'owner':'patmik',
    'retries' : 5,
    'start_date': datetime(2024, 6, 1),
}

with DAG(
    dag_id='Place_of_residence',
    template_searchpath="/opt/airflow/db/queries",
    default_args=default_args,
    schedule_interval='@daily',
    catchup=False,
) as dag:

    street_names_pipeline = PythonOperator(
        task_id='street_names',
        python_callable=street_names_pipeline
    )

    doors_pipeline = PythonOperator(
        task_id ='doors',
        python_callable=doors_pipeline
    )

    plots_pipeline = PythonOperator(
        task_id ='plots',
        python_callable=plots_pipeline
    )

    person_address_pipeline = PythonOperator(
        task_id ='person_address',
        python_callable=person_address_pipeline
    )

    door_plot_maping = PostgresOperator(
    task_id='door_plot_maping',
    postgres_conn_id='target_postgres',
    sql='door_plot_maping.sql'
    )

    misspelled_street_names_mapping = PostgresOperator(
    task_id='misspelled_street_names_mapping',
    postgres_conn_id='target_postgres',
    sql='misspelled_street_names_mapping.sql'
    )

    table_people_with_households = PostgresOperator(
        task_id = 'create_table_people_with_households',
        postgres_conn_id="target_postgres",
        sql="""
        CREATE TABLE IF NOT EXISTS people_with_households (
            person_id INTEGER PRIMARY KEY,
            person_name VARCHAR(40),
            person_surname VARCHAR(40),
            street_id VARCHAR(40),
            street_name VARCHAR(40),
            street_number INTEGER,
            plot_id INTEGER,
            door_id INTEGER,
            door_x INTEGER,
            door_y INTEGER,
            created_at TIMESTAMP DEFAULT NOW()
            );
        """
    )

    insert_people_with_households = PostgresOperator(
        task_id = 'insert_people_with_households',
        postgres_conn_id="target_postgres",
        sql="""
        insert into people_with_households
        (
            person_id,
            person_name,
            person_surname,
            street_id,
            street_name,
            street_number,
            plot_id,
            door_id,
            door_x,
            door_y
        )
        with fitted_streets as (
        SELECT 
            pa.person_id,
            pa.person_name,
            pa.person_surname,
            COALESCE(sm.street_id,msm.street_id) as street_id,
            COALESCE(sm.street_name,msm.street_name) as street_name,
            pa.street_number
        from person_address as pa
        left join misspelled_street_maping as msm
            on pa.street_name = msm.potentially_misspelled_street_name
        left join street_names as sm
            on pa.street_name = sm.street_name
        )
        select DISTINCT
            fs.person_id,
            fs.person_name,
            fs.person_surname,
            fs.street_id,
            fs.street_name,
            fs.street_number,
            dpm.plot_id,
            dpm.door_id,
            d.x as door_x,
            d.y as door_y
        from fitted_streets as fs
        join door_plot_maping as dpm
            on fs.street_name = dpm.street_name
        join doors as d
            on dpm.door_id = d.door_id
        WHERE NOT EXISTS (
        SELECT 1
        FROM people_with_households pwh
        WHERE pwh.person_id = fs.person_id 
        );
        """
    )

    [street_names_pipeline,doors_pipeline,plots_pipeline]>>person_address_pipeline>>[door_plot_maping,misspelled_street_names_mapping]>>table_people_with_households>>insert_people_with_households

