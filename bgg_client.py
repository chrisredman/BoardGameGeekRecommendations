import time
from urllib.parse import urlencode
from xml.etree import ElementTree as ET

from http_client import fetch


class BGG:
    def __init__(self, token):
        self.token = token
        self.next_request = 0

    def request(self, endpoint, **params):
        time.sleep(max(0, self.next_request - time.monotonic()))
        url = f"https://boardgamegeek.com/xmlapi2/{endpoint}?{urlencode(params, safe=',')}"
        root = ET.fromstring(fetch(url, self.token))
        self.next_request = time.monotonic() + 5
        if root.tag != "items" or root.find(".//error") is not None:
            raise ValueError(f"Invalid BGG {endpoint} response")
        return root

    def owned(self, username):
        root = self.request("collection", username=username, own=1)
        items = root.findall("item")
        if len(items) != int(root.attrib["totalitems"]):
            raise ValueError("Incomplete BGG collection")
        return {int(item.attrib["objectid"]) for item in items}

    def games(self, ids):
        ids = sorted(ids)
        for start in range(0, len(ids), 20):
            batch = ids[start:start + 20]
            root = self.request("thing", id=",".join(map(str, batch)), stats=1)
            items = root.findall("item")
            if {int(item.attrib["id"]) for item in items} != set(batch):
                raise ValueError(f"Incomplete detail response for IDs {batch}")
            yield from items
