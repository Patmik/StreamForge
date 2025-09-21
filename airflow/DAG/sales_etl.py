from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.providers.postgres.operators.postgres import PostgresOperator
from airflow.sensors.external_task import ExternalTaskSensor
from datetime import datetime
from airflow.providers.postgres.hooks.postgres import PostgresHook
import pandas as pd



def sales_pipeline():
    script_path = "/opt/airflow/data-pipeline/sales_pipeline.py"
    scope = {"__file__": script_path}
    exec(open(script_path).read(), scope)
    scope["main"]()


def customers_pipeline():
    script_path = "/opt/airflow/data-pipeline/customers_pipeline.py"
    scope = {"__file__": script_path}
    exec(open(script_path).read(), scope)
    scope["main"]()


def export_earnings_table_to_csv():
    hook = PostgresHook(postgres_conn_id="target_postgres")
    sql = "SELECT * FROM earnings"
    df = hook.get_pandas_df(sql)
    df.to_csv("/opt/airflow/data/notebooks/data_from_postgres/earnings.csv",index=False)

def sales_anomaly_detection():
    script_path = "/opt/airflow/data-pipeline/sales_anomaly_detection_pipeline.py"
    scope = {"__file__": script_path}
    exec(open(script_path).read(), scope)
    scope["main"]()

default_args = {
    'owner':'patmik',
    'retries' : 5,
    'start_date': datetime(2024, 6, 1),
}

with DAG(
    dag_id='Sales_pipeline',
    template_searchpath="/opt/airflow/db/queries",
    default_args=default_args,
    schedule_interval='@daily',
    catchup=False,
) as dag:
    
    # wait_for_create_table = ExternalTaskSensor(
    #     task_id='wait_for_create_table',
    #     external_dag_id='create_tables',          # ID drugiego DAG-a
    #     external_task_id='create_tables',    # ID taska w tamtym DAG-u
    #     mode='poke',
    #     timeout=600,
    #     poke_interval=30,
    # )

    sales_pipeline = PythonOperator(
        task_id='sales',
        python_callable=sales_pipeline
    )

    customers_pipeline = PythonOperator(
        task_id ='customers',
        python_callable=customers_pipeline
    )

    table_earnings = PostgresOperator(
        task_id = 'table_earnings',
        postgres_conn_id="target_postgres",
        sql="""
        CREATE TABLE IF NOT EXISTS earnings (
            id INTEGER PRIMARY KEY,
            customer_id VARCHAR(10),
            email VARCHAR(40),
            category VARCHAR(40),
            product VARCHAR(40),
            earnings FLOAT,
            date_ DATE
            );
        """
    )

    insert_earnings = PostgresOperator(
        task_id = 'insert_earnings',
        postgres_conn_id="target_postgres",
        sql="""
        insert into earnings
        (
            id,
            customer_id,
            email,
            category,
            product,
            earnings,
            date_
        )
        select 
            row_number() over(order by s.date_, s.category, s.product) + coalesce((select max(id) from earnings),0) as id,
            c.customer_id,
            c.email,
            s.category,
            s.product,
            (s.quantity * s.price) as earnings,
            cast(s.date_ as date) as date_
        from sales as s
        join customers as c
            on s.customer_id = c.customer_id
        where not exists (
            select 1
            from earnings e
            where e.customer_id = c.customer_id
                and e.date_ = cast(s.date_ as date)
    );
    """
    )
    
    export_earnings = PythonOperator(
        task_id = "export_earnings",
        python_callable = export_earnings_table_to_csv
    )

    sales_anomaly_pipeline = PythonOperator(
        task_id ='sales_anomaly_pipeline',
        python_callable=sales_anomaly_detection
    )

    sales_anomaly_flags = PostgresOperator(
        task_id='sales_anomaly_flags',
        postgres_conn_id='target_postgres',
        sql='sales_anomaly_detection.sql'
    )

    [sales_pipeline,customers_pipeline]>>table_earnings>>insert_earnings>>export_earnings>>sales_anomaly_pipeline>>sales_anomaly_flags