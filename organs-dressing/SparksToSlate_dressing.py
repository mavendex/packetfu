"""Style draft for SparksToSlate. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "SparksToSlate",
    "cli": "sparkstoslate",
    "banner": "Pull book-title candidates from a knowings log.",
    "summary": "Read a knowings log and print the book-title candidates that appear most often. The program file is sparks-to-slate.py. A candidate is a quoted phrase, or an unquoted title-case run, of at most eight words. Repeats collapse to one line.",
    "bounds": "This draft does not read a log. The program reads one local file you pass, writes nothing, and sends nothing.",
    "arguments": [
        ["LOG", "A knowings stream log. Each line is [date] CURSOR = n | KNOWING = text."],
    ],
    "options": [
        ["--top N", "How many titles to print, most frequent first. Default: 10."],
    ],
    "output": [
        ["note", "The log you named, and how many lines parsed."],
        ["ok", "How many distinct titles, then one line each."],
        ["warn", "Lines that were not knowings, or a log with no title."],
        ["fail", "The log is missing or is not utf-8."],
        ["next", "A note that repeats were collapsed and nothing was written."],
    ],
    "sample": [
        ["note", "source", "knowings.log"],
        ["note", "parsed", "12"],
        ["ok", "titles", "3"],
        ["ok", "title", "The Dispossessed (4)"],
        ["warn", "unparsed", "1"],
        ["next", "kept", "deduped"],
    ],
    "example": "sparkstoslate --top 10 knowings.log",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
