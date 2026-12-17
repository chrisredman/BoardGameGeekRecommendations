import config


def recommended(game, players):
    path = f"./poll[@name='suggested_numplayers']/results[@numplayers='{players}']/result"
    try:
        votes = {node.attrib["value"]: int(node.attrib["numvotes"])
                 for node in game.findall(path)}
        return votes["Best"] + votes["Recommended"] > votes["Not Recommended"]
    except (KeyError, ValueError):
        return False


def select(games, rankings):
    rows = []
    for game in games:
        game_id = int(game.attrib["id"])
        source = rankings[game_id]
        try:
            rating = float(game.find("statistics/ratings/average").get("value"))
            weight = float(game.find("statistics/ratings/averageweight").get("value"))
        except (AttributeError, TypeError, ValueError):
            continue
        if not (config.MIN_RATING <= rating <= 10 and
                config.MIN_WEIGHT <= weight <= config.MAX_WEIGHT and
                recommended(game, config.PLAYERS)):
            continue
        name = game.find("name[@type='primary']")
        year = game.find("yearpublished")
        duration = game.find("playingtime")
        rows.append({
            "Rank": int(source["Rank"]),
            "Name": name.get("value") if name is not None else source["Name"],
            "Year Published": year.get("value") if year is not None else source.get("Year", ""),
            "Playing Time": duration.get("value") if duration is not None else "",
            "User Rating": round(rating, 2),
            "Weight": round(weight, 2),
            "Thumbnail": game.findtext("thumbnail") or source.get("Thumbnail", ""),
            "URL": f"https://boardgamegeek.com/boardgame/{game_id}",
        })
    return sorted(rows, key=lambda row: row["Rank"])
