import pandas as pd

import os
from sqlalchemy import create_engine, text,inspect
from dotenv import load_dotenv
from airflow.providers.postgres.hooks.postgres import PostgresHook


class Loging:
    def __init__(self, conn_id="target_postgres"):
        hook = PostgresHook(postgres_conn_id=conn_id)
        self.engine = hook.get_sqlalchemy_engine()


class Loader:
    def __init__(self, data: pd.DataFrame, target_table, conn_id="target_postgres"):
        self.data = data
        self.target_table = target_table
        self.logging_data_base = Loging(conn_id)

    def load(self):
        inspector = inspect(self.logging_data_base.engine)
        columns_in_order = [col['name'] for col in inspector.get_columns(self.target_table)]
        self.data = self.data[columns_in_order] 
        self.data.to_sql(self.target_table, self.logging_data_base.engine, if_exists='replace', index=False)
        




