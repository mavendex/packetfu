"""Style draft for Visualize. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "Visualize",
    "cli": "visualize",
    "banner": "Draw a local table as a chart file you name.",
    "summary": "Read one local table and write a bar, line, or histogram image beside it.",
    "bounds": "Reads a table you pass and writes one image on this machine. Does not open the network.",
    "arguments": [
        ["FILE", "Path to a CSV or JSON table on this machine."],
    ],
    "options": [
        ["--chart KIND", "Chart form: bar, line, or hist. Default: bar."],
        ["--out PATH", "Image path to write. Default: beside FILE."],
    ],
    "output": [
        ["note", "The table and the chart form you named."],
        ["ok", "Row count and the series column."],
        ["warn", "A series too thin to draw cleanly."],
        ["fail", "The file is missing or is not a table."],
        ["next", "The image path that would be written."],
    ],
    "sample": [
        ["note", "source", "sales.csv"],
        ["note", "chart", "bar"],
        ["ok", "rows", "240"],
        ["ok", "series", "month"],
        ["next", "wrote", "sales.bar.png"],
    ],
    "example": "visualize --chart bar --out sales.bar.png sales.csv",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
