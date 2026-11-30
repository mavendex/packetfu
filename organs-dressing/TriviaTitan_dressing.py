"""Style draft for TriviaTitan. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "TriviaTitan",
    "cli": "triviatitan",
    "banner": "Ask the next question from a trivia file you wrote.",
    "summary": "Read a local question file and print one unanswered question. The score stays hidden unless you pass --score.",
    "bounds": "Reads a file you pass. Does not fetch questions and does not keep a score for anyone but you.",
    "arguments": [
        ["FILE", "Path to a trivia file you wrote on this machine."],
    ],
    "options": [
        ["--score", "Print the running tally after the question."],
    ],
    "output": [
        ["note", "The question file, and a waiting line when an answer is not in yet."],
        ["ok", "How many questions remain, and the question text."],
        ["warn", "A question with no answer key in the file."],
        ["fail", "The file is missing, empty, or already finished."],
        ["next", "Whether the score line is shown."],
    ],
    "sample": [
        ["note", "source", "desk.trivia"],
        ["ok", "left", "12"],
        ["ok", "question", "Which year-rule makes a leap year?"],
        ["note", "answer", "(waiting)"],
        ["next", "score", "hidden"],
    ],
    "example": "triviatitan --score desk.trivia",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
