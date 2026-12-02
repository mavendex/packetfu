"""Style draft for TranslateMaster. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "TranslateMaster",
    "cli": "translatemaster",
    "banner": "Translate text you supply and mark unsure lines.",
    "summary": "Read a local text and print a translation into the language you name. Lines that are not certain stay marked unsure.",
    "bounds": "Reads a file you pass and does not overwrite it. Unsure lines are never printed as if they were sure.",
    "arguments": [
        ["FILE", "Path to text on this machine."],
    ],
    "options": [
        ["--to CODE", "Language code to translate into, such as es or fr."],
        ["--out PATH", "Where to write the translation. Default: beside FILE."],
    ],
    "output": [
        ["note", "The source file and the language code."],
        ["ok", "How many lines were sure."],
        ["warn", "A line marked unsure, by number."],
        ["fail", "The file is missing, empty, or the language code is blank."],
        ["next", "The translation path that would be written."],
    ],
    "sample": [
        ["note", "source", "note.txt"],
        ["note", "to", "es"],
        ["ok", "lines", "6"],
        ["ok", "sure", "5"],
        ["warn", "unsure", "line 4"],
        ["next", "wrote", "note.es.txt"],
    ],
    "example": "translatemaster --to es --out note.es.txt note.txt",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
