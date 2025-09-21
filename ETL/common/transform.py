import pandas as pd

class Transformer:
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.dropna()
        df.columns = [col.lower() for col in df.columns]
        return df