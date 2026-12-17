import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def fetch(url, token=None):
    headers = {"User-Agent": "BoardGameGeekRecommendations/1.0"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    for attempt in range(4):
        delay = 5 * (2 ** attempt)
        try:
            with urlopen(Request(url, headers=headers), timeout=30) as response:
                if response.status == 200:
                    return response.read()
                if response.status != 202:
                    raise RuntimeError(f"Unexpected HTTP status {response.status}")
        except HTTPError as error:
            if error.code in (401, 403) and "boardgamegeek.com/" in url:
                raise RuntimeError("BGG denied access. Check BGG_API_TOKEN and app approval.") from error
            if error.code not in (429, 500, 502, 503, 504) or attempt == 3:
                raise
            retry = error.headers.get("Retry-After", "")
            if retry.isdigit():
                delay = max(delay, int(retry))
        except (URLError, TimeoutError):
            if attempt == 3:
                raise
        if attempt < 3:
            time.sleep(delay)
    raise RuntimeError("Request still queued after four attempts")
