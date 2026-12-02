"""Style draft for SecureSentry. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "SecureSentry",
    "cli": "securesentry",
    "banner": "Report listening ports, file modes, and services.",
    "summary": "A read-only posture report for this machine: listening ports, modes on .ssh, .gnupg, and .aws, world-writable files, and house service state.",
    "bounds": "This draft does not inspect the machine. The organ it describes only reads this host and does not change a file or a service.",
    "arguments": [],
    "options": [
        ["--home PATH", "Home directory whose .ssh, .gnupg, and .aws modes to read."],
        ["--limit N", "How many world-writable paths to list. Default: 20."],
    ],
    "output": [
        ["note", "That the report is about this machine."],
        ["ok", "A listening port, a tight mode, or a service that is active."],
        ["warn", "A loose mode, a world-writable path, or a service that is not active."],
        ["fail", "A path or service list this machine would not show."],
        ["next", "A reminder that nothing was changed."],
    ],
    "sample": [
        ["note", "host", "this-machine"],
        ["ok", "port", "22/tcp listen"],
        ["warn", "mode", ".ssh is 755"],
        ["warn", "world", "/tmp/scratch (1)"],
        ["ok", "service", "house-digest active"],
        ["next", "changed", "nothing"],
    ],
    "example": "securesentry --limit 20",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
