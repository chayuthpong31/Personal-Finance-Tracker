import pytest
import pandas as pd
import matplotlib.pyplot as plt

import main
from main import CSV

# Switch CSV.CSV_PATH to temporary path and return the temporaray path
@pytest.fixture
def temp_csv(tmp_path, monkeypatch):
    """temporary file"""
    path = tmp_path / "test.csv"
    monkeypatch.setattr(CSV, "CSV_PATH", str(path)) 
    return path

# init_csv
def test_init_csv_create_file(temp_csv):

    CSV.init_csv()

    df = pd.read_csv(temp_csv)
    assert list(df.columns) == CSV.columns # Check columns
    assert df.empty # No data

def test_init_csv_keeps_existing_data(temp_csv):
    content = "date,amount,category,description\n01-01-2027,50000,I,Salary"
    temp_csv.write_text(content)

    CSV.init_csv()

    assert temp_csv.read_text() == content

# add_entry
def test_add_entry(temp_csv, capsys):
    CSV.init_csv()
    CSV.add_entry("01-01-2027", 50000, "I", "Salary")
    CSV.add_entry("02-01-2027", 100, "E", "Milk Tea, 2 cups")
    
    df = pd.read_csv(temp_csv)
    assert df.to_dict("records") == [
        {"date": "01-01-2027", "amount": 50000, "category":"I", "description":"Salary"},
        {"date": "02-01-2027", "amount": 100, "category":"E", "description":"Milk Tea, 2 cups"}
    ]

    assert "Entry added successfully" in capsys.readouterr().out

# add
def test_add(monkeypatch):
    saved = []
    monkeypatch.setattr(main, "get_date", lambda prompt, allow_default=False: "01-01-2027")
    monkeypatch.setattr(main, "get_amount", lambda: 129.75)
    monkeypatch.setattr(main, "get_category", lambda: "E")
    monkeypatch.setattr(main, "get_description", lambda: "2 pieces of pizza")
    monkeypatch.setattr(CSV, "add_entry", lambda *args: saved.append(args))

    main.add()

    assert saved == [("01-01-2027",129.75, "E", "2 pieces of pizza")]

# get transaction
@pytest.fixture
def sample_csv(temp_csv):
    # Create temporary file with data inside
    temp_csv.write_text(
        "date,amount,category,description\n"
        "10-12-2026,300.0,E,Groceries\n"
        "05-12-2026,1000.0,I,Salary\n"
        "01-01-2027,200.0,E,Party\n"
        "04-12-2026,999.0,E,Before range\n"
        "02-01-2027,999.0,I,After range\n"
    )

    return temp_csv

def test_get_transaction_filtered_by_date(sample_csv, capsys):
    CSV.get_transaction("05-12-2026", "01-01-2027")

    output = capsys.readouterr().out
    assert "Salary" in output
    assert "Groceries" in output
    assert "Party" in output
    assert "Before range" not in output
    assert "After range" not in output

def test_get_transaction_sorted_by_date(sample_csv, capsys):
    CSV.get_transaction("05-12-2026", "01-01-2027")

    output = capsys.readouterr().out
    assert output.index("Salary") < output.index("Groceries") < output.index("Party")

def test_get_transaction_summary(sample_csv, capsys):
    CSV.get_transaction("05-12-2026", "01-01-2027")

    output = capsys.readouterr().out
    assert "Total Income: $1000.00" in output
    assert "Total Expense: $500.00" in output
    assert "Net Saving: $500.00" in output

def test_get_transaction_no_data(sample_csv, capsys):
    CSV.get_transaction("01-06-2026", "06-06-2026")

    output = capsys.readouterr().out

    assert "No transactions found in this date range" in output

def test_get_transaction_invalid_date(sample_csv):
    with pytest.raises(ValueError):
        CSV.get_transaction("2026-12-05", "01-01-2027")

# main
@pytest.fixture
def menu(monkeypatch):
    """Fake select and record menu"""
    calls = []

    def run(*answer):
        values = iter(answer)
        monkeypatch.setattr("builtins.input", lambda prompt: next(values))
        main.main()
        return calls

    monkeypatch.setattr(main, "add", lambda: calls.append("add"))
    monkeypatch.setattr(
        CSV, "get_transaction",
        lambda start, end: calls.append(("view", start, end))  
        )
    return run

def test_main_exit(menu, capsys):
    assert menu("3") == []
    assert "Exit..." in capsys.readouterr().out

def test_main_add(menu):
    assert menu("1","3") == ["add"]

def test_main_view(menu):
    calls = menu("2", "31-12-2026", "01-01-2027", "3")
    assert calls == [("view", "31-12-2026", "01-01-2027")]

@pytest.mark.parametrize("bad", ["", "0", "4", "abc"])
def test_main_invalid_input(menu, capsys, bad):
    assert menu(bad, "3") == []
    assert "Invalid choice." in capsys.readouterr().out

# plot_transaction
@pytest.fixture
def no_show(monkeypatch):
    # Not open graph window
    plt.switch_backend("Agg")
    shown = []
    monkeypatch.setattr(plt, "show", lambda: shown.append(True))
    yield shown
    plt.close("all")

def make_df(rows):
    df = pd.DataFrame(rows, columns=["date", "amount", "category", "description"])
    df["date"] = pd.to_datetime(df["date"], format='%d-%m-%y')
    return df

def line_values():
    # Get y values from each line in graph
    return {line.get_label(): list(line.get_ydata()) for line in plt.gca().get_lines()}

def test_plot_daily_totals(no_show):
    df = make_df([
        ("01-01-2027", 1000.0, "I", "Salary"),
        ("01-01-2027", 100.0, "E", "Food"),
        ("01-01-2027", 50.0, "E", "Taxi"),      # in the same day need
        ("03-01-2027", 200.0, "E", "Book"),     
    ])

    main.plot_transaction(df)

    assert line_values() == {
        "income": [1000.0, 0.00, 0.00],
        "expense": [150.00, 0.00, 200.00],
    }

    assert no_show == [True]

def test_plot_only_expense(no_show):
    df = make_df([
        ("01-01-2027", 100.0, "E", "Food")
    ])

    main.plot_transaction(df)

    assert line_values() == {"income": [0.00], "expense": [100.00]}

    assert no_show == [True]

def test_plot_does_not_change_df(no_show):
    df = make_df([("01-01-2027", 100.0, "E", "Food")])
    origin = df.copy()

    main.plot_transaction(df)

    pd.testing.assert_frame_equal(df, origin)