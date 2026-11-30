"""Style draft for DataDigger. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "DataDigger",
    "cli": "datadigger",
    "banner": "Name the columns and the gaps in a table you already hold.",
    "summary": "Read one local CSV or JSON file and report column names, blank counts, and a guessed field type.",
    "bounds": "Reads a file you pass on this machine. Does not open the network.",
    "arguments": [
        ["FILE", "Path to a CSV or JSON table on this machine."],
    ],
    "options": [
        ["--card PATH", "Write the same lines to a local card file."],
    ],
    "output": [
        ["note", "The file you named."],
        ["ok", "Column count, then one line per column."],
        ["warn", "A column with blank cells, and how many."],
        ["fail", "The file is missing or is not a table."],
        ["next", "The card path, when you asked for one."],
    ],
    "sample": [
        ["note", "source", "sales.csv"],
        ["ok", "columns", "4"],
        ["ok", "column", "date (date)"],
        ["warn", "blanks", "price (12)"],
        ["next", "card", "sales.card.txt"],
    ],
    "example": "datadigger --card sales.card.txt sales.csv",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
