"""Style draft for ControlMaster. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "ControlMaster",
    "cli": "controlmaster",
    "banner": "Show unit state and whether named processes live.",
    "summary": "Print systemd unit states and whether named processes are alive. Read-only unless you pass the restart flag for one unit.",
    "bounds": "This draft does not query units or signal a process. The organ it describes restarts a unit only when the operator passes the flag.",
    "arguments": [
        ["FILE", "Unit names and process names, one per line, in a file you wrote."],
    ],
    "options": [
        ["--process NAME", "A process name whose liveness to print."],
        ["--restart UNIT", "Restart this one unit. Omitted means read-only."],
    ],
    "output": [
        ["note", "That the board is this machine, and whether restart was asked."],
        ["ok", "A unit that is active, or a process that is alive."],
        ["warn", "A unit that is inactive, or a process that is missing."],
        ["fail", "A unit name this machine does not know."],
        ["next", "Whether a restart was invoked. Default is not invoked."],
    ],
    "sample": [
        ["note", "host", "this-machine"],
        ["ok", "unit", "house-digest active"],
        ["warn", "unit", "house-backup inactive"],
        ["ok", "process", "digest alive"],
        ["next", "restart", "not invoked"],
    ],
    "example": "controlmaster --process digest board.txt",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
