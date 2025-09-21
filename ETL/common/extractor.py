import pandas as pd
from airflow.providers.postgres.hooks.postgres import PostgresHook


class Extractor:
    def __init__(self, file_path: str):
        self.file_path = file_path

    def extract(self) -> pd.DataFrame:
        return pd.read_csv(self.file_path)
    
    def extract_sql(self, table_name, conn_id="target_postgres") ->pd.DataFrame:
        hook = PostgresHook(postgres_conn_id=conn_id)
        sql = f'SELECT * FROM "{table_name}"'
        return hook.get_pandas_df(sql)
