from common.base import BaseETL
from common.extractor import Extractor
from common.transform import Transformer
from common.load import Loader

from sqlalchemy import create_engine
from datetime import datetime


today = datetime.today().strftime('%Y-%m-%d')

input_table = 'earnings'
table = 'sales_anomaly_data'


class SalesAnomaly(BaseETL):
    def __init__(self,table, input_table):
        self.table = table
        self.input_table = input_table

    def extract(self):
        data = Extractor(None).extract_sql(input_table,conn_id="target_postgres")
        return data
    
    def transform(self, data):
        data = Transformer().clean_data(data)
        data = (
            data[['date_','category','earnings']]
                .groupby('date_', as_index=False)['earnings'].sum()
                .assign(cumulative_earnings=lambda df: df['earnings'].cumsum())
            )
        return data
    
    def load(self,data):
        data = Loader(data,self.table,conn_id='target_postgres').load()

def main():
    etl = SalesAnomaly(table,input_table)
    etl.run()

if __name__ == '__main__':
    main()