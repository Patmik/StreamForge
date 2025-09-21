from common.base import BaseETL
from common.extractor import Extractor
from common.transform import Transformer
from common.load import Loader

from sqlalchemy import create_engine
from datetime import datetime
from pathlib import Path


today = datetime.today().strftime('%Y-%m-%d')

base_dir = Path(__file__).resolve().parent.parent
input_path = base_dir / "data" / "person_address.csv"
table = "person_address"


class PersonAddress(BaseETL):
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
    etl = PersonAddress(input_path, table)
    etl.run()

if __name__ == "__main__":
    main()

