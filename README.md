# BoardGameGeek recommendations

Requires Python 3.10+ with only the standard library. Run commands from this folder.

1. Set your username, rating, weight, rank and player count in config.py.
2. Follow [BGG's API access instructions](https://boardgamegeek.com/using_the_xml_api) to obtain an approved application token. Keep it outside the repository.
3. Run in PowerShell with a session-only token.

```powershell
$env:BGG_API_TOKEN = (Get-Credential -UserName BGG -Message "Enter the API token as the password").GetNetworkCredential().Password
python main.py
Remove-Item Env:BGG_API_TOKEN
```

The program checks up to seven days of [ranking snapshots](https://github.com/beefsack/bgg-ranking-historicals), excludes owned IDs and retrieves [BGG XML API2](https://boardgamegeek.com/wiki/page/bgg_xml_api2) details in batches of 20 spaced five seconds apart. Allow several minutes. A game needs a strict majority of Best and Recommended votes combined among votes for the exact player count. Missing votes, ratings or weights exclude the game. Rank comes from the ranking snapshot.

Dated HTML and CSV files replace same-day reports in M:/GoogleDrive/BoardGameFiles when M:/GoogleDrive exists, otherwise in output beside main.py. Use `python main.py --output reports` to override.

Run `python main.py --rankings-only` to check live rankings without credentials. Run `python -m unittest discover -s tests -v` for offline tests.
