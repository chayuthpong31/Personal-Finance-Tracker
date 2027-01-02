from datetime import datetime
import os 
import pandas as pd
import csv
import matplotlib.pyplot as plt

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

            return filtered_df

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

# Plot transaction into graph
def plot_transaction(df):
    daily = (
        df.pivot_table(index="date", columns="category", values="amount", aggfunc="sum")
        .reindex(columns=["I","E"])
        .asfreq("D")
        .fillna(0)
        )

    plt.figure(figsize=(10,5))
    plt.plot(daily.index, daily["I"], label="income", color="g")
    plt.plot(daily.index, daily["E"], label="expense", color="r")
    plt.xlabel("Date")
    plt.ylabel("Amount")
    plt.title("Income and Expense Over Time")    
    plt.legend()
    plt.grid(True)
    plt.show()

def main():
    while True:
        print("\n1. Add a new transaction")
        print("2. View transaction and summary with in a date range")
        print("3. Exit")
        choice = input("Enter your choice (1-3): ")

        if choice == "1":
            add()
        elif choice == "2":
            start_date = get_date("Enter the start date (dd-mm-yyyy): ")
            end_date = get_date("Enter the end date (dd-mm-yyyy) or enter for today's date: ", allow_default=True)
            df = CSV.get_transaction(start_date, end_date)

            if input("Do you want to see a plot? (y/n) ").lower() == 'y':
                plot_transaction(df)
            
        elif choice == "3":
            print("Exit...")
            break
        else:
            print("Invalid choice. Enter 1, 2 or 3.")

if __name__ == "__main__":
    main()
