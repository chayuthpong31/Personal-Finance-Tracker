import datetime
import os 
import pandas as pd

class CSV:

    CSV_FILE_NAME = "transactions_data.csv"
    CSV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), CSV_FILE_NAME)
    columns = ["date", "amount", "category", "description"]

    # Create CSV file if not exists
    @classmethod
    def init_csv(cls):
        try:
            pd.read_csv(cls.CSV_PATH)
        except FileNotFoundError:
            df = pd.DataFrame(columns=cls.columns)
            df.to_csv(cls.CSV_PATH, index=False)

    # Add data in csv file

CSV.init_csv()