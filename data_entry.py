from datetime import datetime
import math

def get_date(prompt:str, allow_default=False):
    DATE_FORMAT = '%d-%m-%Y'

    date_str = input(prompt)

    # if date is empty fill today in date column
    if allow_default and not date_str:
        return datetime.today().strftime(DATE_FORMAT)

    # Validation date format
    try: 
        valid_date = datetime.strptime(date_str, DATE_FORMAT)
        return valid_date.strftime(DATE_FORMAT)
    except ValueError:
        print("Invalid date format. Please enter the date in dd-mm-yyyy format")
        return get_date(prompt, allow_default)
    
def get_amount():

    try:
        amount = float(input("Enter the amount: "))
        # Valid amount minus
        if not math.isfinite(amount) or amount <= 0:
                raise ValueError("Amount must be a non-negative non-zero value")
        return amount
    except ValueError as e: 
        print(e)
        return get_amount()

def get_category():

    category = input("Enter category ('I' for Income) or ('E' for Expense): ").upper().strip()

    CATEGORIES = ['I', 'E']
    # Valid category
    if category in CATEGORIES:
        return category
    else:
        print("Invalid category. Please Enter ('I' for Income) or ('E' for Expense)")
        return get_category()

def get_description():
    description = input("Enter a description (Optional): ").strip()

    return description
