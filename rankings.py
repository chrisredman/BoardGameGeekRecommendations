import csv
import io
from datetime import timedelta
from urllib.error import HTTPError

import config
from http_client import fetch

BASE = "https://raw.githubusercontent.com/beefsack/bgg-ranking-historicals/master/"


def candidates(today):
    for offset in range(7):
        day = today - timedelta(days=offset)
        try:
            data = fetch(f"{BASE}{day}.csv")
        except HTTPError as error:
            if error.code == 404:
                continue
            raise
        rows = csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
        if not {"ID", "Rank", "Average", "Name"} <= set(rows.fieldnames or []):
            raise ValueError("Unexpected rankings CSV header")
        return day, {int(row["ID"]): row for row in rows
                     if 0 < int(row["Rank"]) <= config.MAX_RANK
                     and float(row["Average"]) >= config.MIN_RATING}
    raise RuntimeError("No rankings published in the last seven days")
