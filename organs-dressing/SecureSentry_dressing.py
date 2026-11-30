"""Style draft for SecureSentry. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "SecureSentry",
    "cli": "securesentry",
    "banner": "List sensors this machine reports as open.",
    "summary": "Print a line for the camera, microphone, and screen capture when this computer reports them in use.",
    "bounds": "Asks this machine about itself. Does not listen, record, or look at any other machine.",
    "arguments": [],
    "options": [
        ["--only SENSOR", "Limit the list to one sensor: camera, mic, or screen."],
    ],
    "output": [
        ["note", "That the report is about this machine."],
        ["ok", "A sensor the machine reports as idle."],
        ["warn", "A sensor the machine reports as in use, and the app name it gives."],
        ["fail", "The machine could not answer about its sensors."],
        ["next", "No file is written."],
    ],
    "sample": [
        ["note", "host", "this-machine"],
        ["ok", "camera", "idle"],
        ["warn", "mic", "in use (VoiceMemo)"],
        ["ok", "screen", "idle"],
        ["next", "wrote", "nothing"],
    ],
    "example": "securesentry --only mic",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
