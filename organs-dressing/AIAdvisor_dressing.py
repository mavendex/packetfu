"""Style draft for AIAdvisor. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "AIAdvisor",
    "cli": "aiadvisor",
    "banner": "Offer three edits on a note you wrote.",
    "summary": "Read a local note and print three short edit suggestions. The source file stays as it is.",
    "bounds": "Reads a file you pass. Does not send the note and does not overwrite it.",
    "arguments": [
        ["FILE", "Path to a note or draft on this machine."],
    ],
    "options": [
        ["--focus AIM", "What the three edits aim at: clarity, tone, or cut. Default: clarity."],
    ],
    "output": [
        ["note", "The note and the focus you named."],
        ["ok", "How many edits were offered, then one line each."],
        ["warn", "A paragraph long enough to cut."],
        ["fail", "The file is missing or empty."],
        ["next", "A reminder that the source file was left untouched."],
    ],
    "sample": [
        ["note", "source", "brief.md"],
        ["note", "focus", "clarity"],
        ["ok", "edits", "3"],
        ["ok", "edit", "1 open with the ask"],
        ["warn", "long", "paragraph 2 (180 words)"],
        ["next", "file", "untouched"],
    ],
    "example": "aiadvisor --focus clarity brief.md",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
