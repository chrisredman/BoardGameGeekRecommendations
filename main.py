import argparse
import os
from datetime import date
from pathlib import Path
from xml.etree.ElementTree import ParseError

import config
from bgg_client import BGG
from exporters import export
from rankings import candidates
from recommendations import select


def run(output, rankings_only=False):
    today = date.today()
    day, ranked = candidates(today)
    print(f"{len(ranked)} candidates from {day}", flush=True)
    if rankings_only:
        return
    client = BGG(os.getenv("BGG_API_TOKEN"))
    owned = client.owned(config.USERNAME)
    remaining = ranked.keys() - owned
    print(f"Fetching details for {len(remaining)} unowned games", flush=True)
    rows = select(client.games(remaining), ranked)
    export(rows, output, today)
    print(f"Saved {len(rows)} recommendations to {output}")


def main():
    parser = argparse.ArgumentParser(description="Generate board game recommendations")
    parser.add_argument("--output", type=Path, default=config.OUTPUT)
    parser.add_argument("--rankings-only", action="store_true", help="Check rankings without BGG")
    args = parser.parse_args()
    try:
        run(args.output, args.rankings_only)
    except (OSError, RuntimeError, ValueError, KeyError, ParseError) as error:
        parser.exit(1, f"Recommendation run failed: {error}\n")


if __name__ == "__main__":
    main()
