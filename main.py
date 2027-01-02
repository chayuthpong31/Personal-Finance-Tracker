from datetime import datetime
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

    # Get view summary transaction
    @classmethod
    def get_transaction(cls, start_date:datetime, end_date:datetime):
        date_format = '%d-%m-%Y'
        df = pd.read_csv(CSV.CSV_PATH)
        df["date"] = pd.to_datetime(df["date"], format=date_format)
        start_date = datetime.strptime(start_date, date_format)
        end_date = datetime.strptime(end_date, date_format)

        filtered_df = df.loc[df["date"].between(start_date, end_date)].sort_values("date")

        print(f"===================== Transactions lists from {start_date.strftime(date_format)} to {end_date.strftime(date_format)} ==================================")
        if filtered_df.empty:
            print("No transactions found in this date range")
        else:
            print(filtered_df.to_string(
                index=False, 
                formatters={"date": lambda d: d.strftime(date_format)}
                ))

        print("========================================= Summary View =========================================================")

        total_income = filtered_df["amount"].loc[filtered_df["category"] == "I"].sum()
        total_expense = filtered_df["amount"].loc[filtered_df["category"] == "E"].sum()
        net_saving = total_income - total_expense

        print(f"Total Income: ${total_income:.2f}")
        print(f"Total Expense: ${total_expense:.2f}")
        print(f"Net Saving: ${net_saving:.2f}")

        print("=================================================================================================================")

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
