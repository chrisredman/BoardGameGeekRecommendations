import csv
from html import escape

FIELDS = ("Rank", "Name", "Year Published", "Playing Time", "User Rating",
          "Weight", "Thumbnail", "URL")


def export(rows, directory, day):
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / f"{day}.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    with (directory / f"{day}.html").open("w", encoding="utf-8") as file:
        print(f'<!doctype html><meta charset="utf-8"><title>Recommendations {day}</title>',
              '<style>body{font:16px system-ui}td,th{padding:.6em}tr:nth-child(even){background:#eef4fa}</style>',
              f'<h1>Recommendations for {day}</h1>',
              '<p>Data from <a href="https://boardgamegeek.com/">BoardGameGeek</a></p>',
              '<table><tr>', file=file)
        for key in FIELDS[:-1]:
            print(f"<th>{key}</th>", file=file)
        print("</tr>", file=file)
        for row in rows:
            cells = {key: escape(str(value)) for key, value in row.items()}
            cells["Name"] = '<a href="{URL}">{Name}</a>'.format(**cells)
            src = cells["Thumbnail"]
            cells["Thumbnail"] = f'<img width="80" alt="" src="{src}">' if src.startswith("https://") else ""
            print("<tr>" + "".join(f"<td>{cells[k]}</td>" for k in FIELDS[:-1]) + "</tr>", file=file)
        print("</table>", file=file)
