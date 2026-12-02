"""Style draft for LinguaLyrics. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "LinguaLyrics",
    "cli": "lingualyrics",
    "banner": "Count lines and stresses in words you supply.",
    "summary": "Read a local text of your own and print the line count, a stress sketch, and a note on how the line ends rhyme.",
    "bounds": "Reads a file you pass. Does not fetch lyrics or anyone else's songs.",
    "arguments": [
        ["FILE", "Path to your own text on this machine."],
    ],
    "options": [
        ["--end-rhyme", "Add a note on the last word of each line."],
    ],
    "output": [
        ["note", "The text file you named."],
        ["ok", "Line count and the stress pattern."],
        ["warn", "A line whose ending only half-rhymes."],
        ["fail", "The file is missing or empty."],
        ["next", "The rhyme scheme, when you asked for endings."],
    ],
    "sample": [
        ["note", "source", "verse.txt"],
        ["ok", "lines", "8"],
        ["ok", "stresses", "4 per line"],
        ["warn", "slant", "line 6"],
        ["next", "rhyme", "ABAB"],
    ],
    "example": "lingualyrics --end-rhyme verse.txt",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
