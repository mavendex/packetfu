"""Style draft for Actuate. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "Actuate",
    "cli": "actuate",
    "banner": "Show the next unchecked line of a checklist you wrote.",
    "summary": "Read a local checklist and print the next line that is not checked. The line is shown, not run.",
    "bounds": "Reads a file you pass. Does not execute the line and does not call a shell.",
    "arguments": [
        ["FILE", "Path to a checklist you wrote on this machine."],
    ],
    "options": [
        ["--mark", "Record that you finished the printed line. Off unless you pass it."],
    ],
    "output": [
        ["note", "The checklist, and the line text when one is open."],
        ["ok", "How many lines are still open, and which line is next."],
        ["warn", "A line that is blank or has no verb."],
        ["fail", "The file is missing, or every line is already checked."],
        ["next", "Whether the file would be marked. Default is unmarked."],
    ],
    "sample": [
        ["note", "source", "checklist.txt"],
        ["ok", "open", "4"],
        ["ok", "step", "line 2"],
        ["note", "line", "back up the notes folder"],
        ["next", "file", "unmarked"],
    ],
    "example": "actuate checklist.txt",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
