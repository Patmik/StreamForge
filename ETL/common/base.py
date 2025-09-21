from abc import ABC, abstractmethod
import pandas as pd


class BaseETL(ABC):
    
    def run(self):
        data = self.extract()
        data = self.transform(data)
        self.load(data)
        
    @abstractmethod
    def extract(self):
        pass

    @abstractmethod
    def transform(self,data):
        pass

    @abstractmethod
    def load(self,data,table):
        pass

