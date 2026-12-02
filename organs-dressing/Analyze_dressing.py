"""Style draft for Analyze. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "Analyze",
    "cli": "analyze",
    "banner": "Count a local table into a few plain lines.",
    "summary": "Read one local table and print the row count, the numeric spread, and the top values of a column you name.",
    "bounds": "Reads a file you pass on this machine. Does not open the network and does not write unless you pass --card.",
    "arguments": [
        ["FILE", "Path to a CSV or JSON table on this machine."],
    ],
    "options": [
        ["--group COLUMN", "Column to tally. Default: the first column."],
        ["--card PATH", "Write the same lines to a local card file."],
    ],
    "output": [
        ["note", "The file and the column you named."],
        ["ok", "Row count and how many groups were found."],
        ["warn", "A group with too few rows to trust."],
        ["fail", "The file is missing, or the column is not there."],
        ["next", "The card path, when you asked for one."],
    ],
    "sample": [
        ["note", "source", "sales.csv"],
        ["note", "group", "region"],
        ["ok", "rows", "240"],
        ["ok", "groups", "4"],
        ["warn", "thin", "south (3 rows)"],
        ["next", "card", "sales.card.txt"],
    ],
    "example": "analyze --group region sales.csv",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
