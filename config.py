from pathlib import Path

USERNAME = "creamedcorn"
MIN_RATING = 6.5
MIN_WEIGHT = 2.8
MAX_WEIGHT = 5.1
PLAYERS = 2
MAX_RANK = 800
OUTPUT = Path("M:/GoogleDrive/BoardGameFiles")
if not OUTPUT.parent.is_dir():
    OUTPUT = Path(__file__).resolve().parent / "output"
