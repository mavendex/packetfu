"""Style draft for MallShelf. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "MallShelf",
    "cli": "mallshelf",
    "banner": "Write one shelf page and leave every price blank.",
    "summary": "Write one self-contained HTML page of organs and one-line descriptions. The program file is mall-shelf.py. It reads ORGANS.md when that file is in the repo, and otherwise a name|one-liner file. Every price is blank.",
    "bounds": "This draft does not write a page. The program writes one local HTML file, does not invent a price, and does not send the page anywhere. A list that does not hold 23 organs is reported as short.",
    "arguments": [
        ["LIST", "Optional name|one-liner file. When omitted, ORGANS.md is read if the repo has it."],
    ],
    "options": [
        ["--out PATH", "Where to write the HTML page."],
        ["--replace", "Overwrite --out when that file is already there."],
    ],
    "output": [
        ["note", "Which list was read, and whether a price column was ignored."],
        ["ok", "The organ count and the page path."],
        ["warn", "The count is not 23, or a row was skipped."],
        ["fail", "No list was found, or the page path could not be written."],
        ["next", "Every price is blank."],
    ],
    "sample": [
        ["note", "source", "organs.txt"],
        ["note", "column", "price ignored"],
        ["ok", "organs", "23"],
        ["ok", "page", "shelf.html"],
        ["next", "price", "blank"],
    ],
    "example": "mallshelf --out shelf.html organs.txt",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
