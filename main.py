import datetime
import os 
import pandas as pd
import csv

from data_entry import get_date, get_amount, get_category, get_description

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
    @classmethod
    def add_entry(cls, date:datetime, amount:float, category:str, description:str):
        new_entry = {
            "date": date,
            "amount": amount,
            "category": category,
            "description": description
        }

        with open(cls.CSV_PATH, "a", newline="") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=cls.columns)
            writer.writerow(new_entry)

        print("Entry added successfully")

# Get input from user and add into csv file
def add():
    date = get_date(
        "Enter the date of transaction (dd-mm-yyyy) or enter for today's date: ", 
        allow_default=True
        )
    amount = get_amount()
    category = get_category()
    description = get_description()

    CSV.add_entry(date, amount, category, description)

