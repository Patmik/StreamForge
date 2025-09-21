from common.base import BaseETL
from common.extractor import Extractor
from common.transform import Transformer
from common.load import Loader

from sqlalchemy import create_engine
from pathlib import Path
from datetime import datetime


today = datetime.today().strftime('%Y-%m-%d')


base_dir = Path(__file__).resolve().parent.parent 
input_path = base_dir / "data" / "street_names.csv"
table = "street_names"


class StreetNames(BaseETL):
    def __init__(self, source_path, table):
        self.source_path = source_path
        self.table = table

    def extract(self):
        data = Extractor(self.source_path).extract()
        return data

    def transform(self,data):
        data = Transformer().clean_data(data)
        return data

    def load(self, data):
        data = Loader(data,self.table).load()



def main():
    etl = StreetNames(input_path, table)
    etl.run()

if __name__ == "__main__":
    main()

