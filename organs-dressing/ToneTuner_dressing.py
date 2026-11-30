"""Style draft for ToneTuner. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "ToneTuner",
    "cli": "tonetuner",
    "banner": "Shift a draft you wrote toward a tone you name.",
    "summary": "Read a local draft and print a line-by-line suggestion in the tone you name. The source file stays as it is.",
    "bounds": "Reads a file you pass. Does not send the draft and does not overwrite it.",
    "arguments": [
        ["FILE", "Path to a draft on this machine."],
    ],
    "options": [
        ["--tone NAME", "Target tone: plain, warm, brief, or formal. Default: plain."],
    ],
    "output": [
        ["note", "The draft and the tone you named."],
        ["ok", "How many lines were read, and how many cuts were suggested."],
        ["warn", "A line left unchanged because the tone already fit."],
        ["fail", "The file is missing or empty."],
        ["next", "The diff path that would be written."],
    ],
    "sample": [
        ["note", "source", "letter.md"],
        ["note", "tone", "brief"],
        ["ok", "lines", "12"],
        ["ok", "cuts", "4"],
        ["warn", "kept", "line 3"],
        ["next", "wrote", "letter.brief.diff"],
    ],
    "example": "tonetuner --tone brief letter.md",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
