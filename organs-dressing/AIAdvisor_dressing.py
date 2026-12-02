"""Style draft for AIAdvisor. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "AIAdvisor",
    "cli": "aiadvisor",
    "banner": "Lay out a decision and leave the choice blank.",
    "summary": "Turn a question you write into a worksheet of options, risks, costs, and house evidence. The recommendation line stays blank for the decider.",
    "bounds": "This draft does not choose. The organ it describes reads a note you pass, does not send it, and does not fill the recommendation.",
    "arguments": [
        ["FILE", "A local note that states the decision."],
    ],
    "options": [
        ["--options N", "How many options to lay on the sheet. Default: 3."],
    ],
    "output": [
        ["note", "The question, and that the recommendation is blank."],
        ["ok", "One option, with its cost."],
        ["warn", "A risk, or evidence the house file does not hold."],
        ["fail", "The note is missing or states no decision."],
        ["next", "The choice, left blank for the decider."],
    ],
    "sample": [
        ["note", "question", "where notes should live"],
        ["ok", "option", "local files"],
        ["ok", "cost", "an evening"],
        ["warn", "risk", "no second copy"],
        ["note", "evidence", "brief.md on disk"],
        ["next", "choice", "blank"],
    ],
    "example": "aiadvisor --options 3 decision.md",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
