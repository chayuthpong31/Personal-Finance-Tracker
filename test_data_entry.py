import pytest
import datetime

from data_entry import get_date, get_amount, get_category, get_description

@pytest.fixture
def fake_input(monkeypatch):
    """Prepare the answer of input() by order"""
    def setup(*answers):
        values = iter(answers)
        monkeypatch.setattr("builtins.input", lambda prompt: next(values))
    
    return setup

# get_date
@pytest.mark.parametrize("text, expected", [
    ("01-01-2027", "01-01-2027"),
    ("1-1-2027", "01-01-2027"),
    ("29-02-2028", "29-02-2028")
])
def test_get_date_valid(fake_input, text, expected):
    fake_input(text)
    assert get_date("Date: ") == expected

def test_get_date_empty(fake_input):
    fake_input("")
    today = datetime.date.today().strftime("%d-%m-%Y")
    assert get_date("Date: ", allow_default=True) == today

@pytest.mark.parametrize("bad", ["", " ", "123", "abc", "2026/12/01", "2026-12-01", "01/12/2026", "01-24-2026", "31-02-2027"])
def test_get_date_invalid_retry(fake_input, capsys, bad):
    fake_input(bad, "01-01-2027")
    assert get_date("Date: ") == "01-01-2027"
    assert "Invalid date format" in capsys.readouterr().out

# get_amount
@pytest.mark.parametrize("text, expected", [
    ("100", 100.0),
    ("99.5", 99.5),
    ("0.01", 0.01),
    (" 25", 25.0),
    ("024", 24.0)
])
def test_get_amount_valid(fake_input, text, expected):
    fake_input(text)
    assert get_amount() == expected

@pytest.mark.parametrize("bad, message",[
    ("0", "non-zero"),
    ("-5", "non-negative"),
    ("1,000", "could not convert"),
    ("abd", "could not convert"),
    ("", "could not convert")
])
def test_get_amount_invalid_retry(fake_input, capsys, bad, message):
    fake_input(bad, "50") # Enter input 2 time 
    assert get_amount() == 50.0 # The second time must correct
    assert message in capsys.readouterr().out

# get_category
@pytest.mark.parametrize("text, expected", [
    ("E", "E"),
    ("I", "I"),
    ("i", "I"),
    ("e", "E"),
    (" i ", "I"),
    (" e", "E"),
    ("i ", "I")
])
def test_get_category_valid(fake_input, text, expected):
    fake_input(text)
    assert get_category() == expected

@pytest.mark.parametrize("bad", ["", " ", "123", "abc", "Income", "Expense", "X"])
def test_get_category_invalid_retry(fake_input, capsys, bad):
    fake_input(bad, "E")
    assert get_category() == "E"
    assert "Invalid category" in capsys.readouterr().out

# get_description
@pytest.mark.parametrize("text", [
    "Lunch",
    "อาหารกลางวัน",
    " Dinner",
    " Birthday Present ",
    "Coffee, 2 cups "
])
def test_get_description(fake_input, text):
    fake_input(text)
    assert get_description() == text.strip()