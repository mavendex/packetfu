"""Style draft for RoverRanger. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "RoverRanger",
    "cli": "roverranger",
    "banner": "Map the files in a folder you name.",
    "summary": "Walk one local directory and print each file's path and size, down to a depth you set.",
    "bounds": "Stays inside the directory you pass on this machine. Does not scan networks or other hosts.",
    "arguments": [
        ["DIR", "Path to a directory on this machine."],
    ],
    "options": [
        ["--depth N", "How many folders down to walk. Default: 2."],
        ["--out PATH", "Where to write the map. Default: beside DIR."],
    ],
    "output": [
        ["note", "The directory and the depth you named."],
        ["ok", "File count and directory count."],
        ["warn", "A directory that contains nothing."],
        ["fail", "The path is missing or is not a directory."],
        ["next", "The map path that would be written."],
    ],
    "sample": [
        ["note", "root", "./notes"],
        ["note", "depth", "2"],
        ["ok", "files", "18"],
        ["ok", "dirs", "3"],
        ["warn", "empty", "drafts/"],
        ["next", "map", "./notes.map.txt"],
    ],
    "example": "roverranger --depth 2 --out notes.map.txt ./notes",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
