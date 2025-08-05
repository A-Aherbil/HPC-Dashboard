# utils.py
import pandas as pd

class DataStore:
    _instance = None

    def __init__(self):
        self.df = pd.DataFrame()

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = DataStore()
        return cls._instance

    def update_data(self, new_df: pd.DataFrame):
        self.df = pd.concat([self.df, new_df], ignore_index=True)
        self.df = self.df.drop_duplicates().reset_index(drop=True)

    def get_latest(self):
        return self.df.copy()

    def get_workers(self):
        return sorted(self.df["worker"].dropna().unique().tolist())
