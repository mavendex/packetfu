"""Style draft for JokeJester. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "JokeJester",
    "cli": "jokejester",
    "banner": "Print one original short joke in a register you name.",
    "summary": "Print a single original joke in the register you name. Nothing is saved unless you pass --out.",
    "bounds": "Writes a joke of its own. Does not pull from a catalog of someone else's material.",
    "arguments": [],
    "options": [
        ["--register NAME", "Voice of the joke: dry, warm, or pun. Default: dry."],
        ["--out PATH", "Save the joke line to a local file."],
    ],
    "output": [
        ["note", "The register you named."],
        ["ok", "That one joke was made, then the joke line."],
        ["warn", "A register that fell back to dry."],
        ["fail", "The register name is not one of the three."],
        ["next", "The save path, or a note that nothing was saved."],
    ],
    "sample": [
        ["note", "register", "dry"],
        ["ok", "joke", "1"],
        ["ok", "line", "The backup is the plan."],
        ["next", "out", "omitted"],
    ],
    "example": "jokejester --register dry",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
