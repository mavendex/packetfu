"""Style draft for RoverRanger. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "RoverRanger",
    "cli": "roverranger",
    "banner": "Simulate F, B, L, and R on a grid with obstacles.",
    "summary": "Apply forward, back, left, and right commands to a rover on a grid you describe, including obstacle cells, then report the path and the final pose.",
    "bounds": "This draft does not move anything. The organ it describes is a simulator on this machine. No hardware.",
    "arguments": [
        ["GRID", "A text grid. One row per line. Mark an obstacle cell with #."],
    ],
    "options": [
        ["--commands TEXT", "Moves to apply, using F, B, L, and R. Default: none."],
        ["--start POSE", "Start cell and facing, as x,y,N. Default: 0,0,N."],
    ],
    "output": [
        ["note", "The grid size and the command string."],
        ["ok", "A step onto an open cell, then the final pose."],
        ["warn", "A move that would enter an obstacle and was refused."],
        ["fail", "The grid is missing, or a command letter is not F, B, L, or R."],
        ["next", "The path of cells. No hardware was touched."],
    ],
    "sample": [
        ["note", "grid", "5x5 obstacles 2"],
        ["note", "commands", "FFRFF"],
        ["ok", "pose", "1,2 facing E"],
        ["warn", "blocked", "F at 2,2"],
        ["next", "path", "0,0 0,1 0,2 1,2"],
        ["next", "hardware", "none"],
    ],
    "example": "roverranger --commands FFRFF yard.grid",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
