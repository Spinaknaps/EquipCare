import json
from pathlib import Path

from examples.early.models import Equipment

from html.parser import HTMLParser


def load_equipment(path: Path) -> list[Equipment]:
    with path.open(encoding="utf-8") as file:
        rows = json.load(file)

    equipment = []
    for row in rows:
        item = Equipment(**row)
        equipment.append(item)

    return equipment

class EquipmentTableParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.rows: list[dict[str, str]] = []
        self._row: list[str] = []
        self._cell: list[str] | None = None

    def handle_starttag(self, tag, attrs) -> None:
        if tag == "tr":
            self._row = []
        elif tag == "td":
            self._cell = []

    def handle_data(self, data: str) -> None:
        if self._cell is not None:
            self._cell.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "td" and self._cell is not None:
            self._row.append("".join(self._cell).strip())
            self._cell = None

        if tag == "tr" and self._row:
            number, name, status = self._row
            self.rows.append({
                "inventory_number": number,
                "name": name,
                "status": status,
            })

def export_html_equipment(source: Path, destination: Path) -> list[dict[str, str]]:
    parser = EquipmentTableParser()
    parser.feed(source.read_text(encoding="utf-8"))
    parser.close()

    with destination.open("w", encoding="utf-8") as file:
        json.dump(parser.rows, file, ensure_ascii=False, indent=2)

    return parser.rows