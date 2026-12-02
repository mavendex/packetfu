"""Style draft for ControlMaster. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "ControlMaster",
    "cli": "controlmaster",
    "banner": "Print status for jobs listed in a file you wrote.",
    "summary": "Read a local list of job names and print the status word you already recorded beside each name.",
    "bounds": "Reads a list you wrote. Does not start, stop, or attach to processes.",
    "arguments": [
        ["FILE", "Path to a job list you wrote on this machine."],
    ],
    "options": [
        ["--state NAME", "Which recorded states to show: any, running, or stopped. Default: any."],
    ],
    "output": [
        ["note", "The list and the state filter you named."],
        ["ok", "A job name and the status word recorded for it."],
        ["warn", "A name with no recorded status."],
        ["fail", "The list is missing or empty."],
        ["next", "A reminder that the list was left as you wrote it."],
    ],
    "sample": [
        ["note", "source", "jobs.txt"],
        ["note", "state", "any"],
        ["ok", "backup", "stopped"],
        ["ok", "digest", "running"],
        ["warn", "unknown", "nightly"],
        ["next", "list", "untouched"],
    ],
    "example": "controlmaster --state running jobs.txt",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
