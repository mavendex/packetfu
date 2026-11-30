#!/usr/bin/env python3
"""sparks-to-slate — candidate book titles from a knowings stream log.

House draft name: SparksToSlate. Python standard library, plus the house
presenter for the record grammar. Reads one local log. Writes nothing.
Sends nothing.
"""

from __future__ import annotations

import importlib.util
import os
import re
import sys
import textwrap
from pathlib import Path

LINE_RE = re.compile(
    r"^\[(?P<date>[^\]]+)\]\s*CURSOR\s*=\s*(?P<cursor>\d+)\s*\|\s*KNOWING\s*=\s*(?P<knowing>.*)$"
)
QUOTE_RE = re.compile(r'["“«]([^"”»]{1,120})["”»]')
CAP = r"[A-Z][\w'’\-]*"
SMALL = (
    r"(?:a|an|the|of|and|or|in|on|for|to|from|with|de|du|la|le|von|"
    r"is|as|by|at|but|nor|yet|so)"
)
TITLE_RE = re.compile(rf"\b({CAP}(?:\s+(?:{CAP}|{SMALL}))*\s+{CAP})\b")
EDGE = " \t.,;:!?-—\"'“”«»"
SINGLE_SKIP = {
    "the",
    "and",
    "but",
    "she",
    "he",
    "they",
    "this",
    "that",
    "when",
    "what",
    "where",
    "why",
    "how",
}


def load_house():
    folder = Path(__file__).resolve().parent.parent / "organs-dressing"
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))
    import cli_style_dressing as dressing

    spec_path = folder / "SparksToSlate_dressing.py"
    loader = importlib.util.spec_from_file_location("SparksToSlate_dressing", spec_path)
    if loader is None or loader.loader is None:
        raise ImportError(f"cannot load {spec_path}")
    module = importlib.util.module_from_spec(loader)
    loader.loader.exec_module(module)
    return dressing, module.SPEC


def clean_title(raw: str, *, allow_single: bool) -> str | None:
    raw_stripped = raw.strip()
    if any(ch in raw_stripped for ch in ".?!"):
        return None
    text = " ".join(raw_stripped.strip(EDGE).split())
    if not text:
        return None
    words = text.split()
    if not words or len(words) > 8 or len(text) > 80:
        return None
    if len(words) == 1:
        if not allow_single:
            return None
        word = words[0]
        if len(word) < 3 or not word[:1].isupper():
            return None
        if word.casefold() in SINGLE_SKIP:
            return None
        return text
    if not any(word[:1].isupper() for word in words):
        return None
    return text


def extract_titles(knowing: str) -> list[str]:
    found: list[str] = []

    def repl(match: re.Match[str]) -> str:
        title = clean_title(match.group(1), allow_single=True)
        if title:
            found.append(title)
        return " "

    rest = QUOTE_RE.sub(repl, knowing)
    for match in TITLE_RE.finditer(rest):
        title = clean_title(match.group(1), allow_single=False)
        if title:
            found.append(title)
    return found


def parse_args(argv: list[str]) -> tuple[dict | None, str]:
    opts = {
        "plain": False,
        "color": False,
        "banner": False,
        "help": False,
        "top": 10,
        "log": None,
    }
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg in ("-h", "--help"):
            opts["help"] = True
        elif arg == "--plain":
            opts["plain"] = True
        elif arg == "--color":
            opts["color"] = True
        elif arg == "--banner":
            opts["banner"] = True
        elif arg == "--top":
            if i + 1 >= len(argv):
                return None, "--top needs a number"
            try:
                opts["top"] = int(argv[i + 1])
            except ValueError:
                return None, "--top needs a number"
            if opts["top"] < 1:
                return None, "--top must be at least 1"
            i += 1
        elif arg.startswith("-"):
            return None, "use --help, --banner, or a log path"
        elif opts["log"] is None:
            opts["log"] = arg
        else:
            return None, "pass one log file"
        i += 1
    return opts, ""


def want_color(opts: dict) -> bool:
    color = sys.stdout.isatty() and os.environ.get("NO_COLOR") is None
    if opts["plain"]:
        color = False
    if opts["color"]:
        color = True
    return color


def print_help(dressing, spec: dict, *, color: bool) -> None:
    print(dressing.render_banner(spec, color=color))
    print()
    print(textwrap.fill(spec["summary"], width=78))
    print()
    print(textwrap.fill(spec["bounds"], width=78))
    print()
    print("usage:")
    print("  sparks-to-slate [--top N] LOG")
    print()
    print("options:")
    print("  -h, --help          Show this help and exit.")
    print("  --plain             Print the same lines without color.")
    print("  --banner            Print only the one-line usage banner.")
    print("  --top N             How many titles to print. Default: 10.")
    print()
    print("Maven Dex Corps · local only · nothing sent")


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    dressing, spec = load_house()
    opts, err = parse_args(argv)
    if opts is None:
        print(dressing.format_line("fail", "flag", err), file=sys.stderr)
        return 2
    color = want_color(opts)
    if opts["help"]:
        print_help(dressing, spec, color=color)
        return 0
    if opts["banner"]:
        if opts["log"] is not None:
            print(
                dressing.format_line("fail", "flag", "use --banner alone"),
                file=sys.stderr,
            )
            return 2
        print(dressing.render_banner(spec, color=color))
        return 0
    if opts["log"] is None:
        print(
            dressing.format_line("fail", "flag", "pass a knowings log"),
            file=sys.stderr,
        )
        return 2

    def emit(kind: str, key: str, value: str) -> None:
        print(dressing.format_line(kind, key, value, color=color))

    path = Path(opts["log"])
    print(dressing.render_banner(spec, color=color))
    emit("note", "source", opts["log"])
    if not path.is_file():
        emit("fail", "source", "missing")
        return 1
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        emit("fail", "encoding", "not utf-8")
        return 1

    parsed = 0
    unparsed = 0
    counts: dict[str, int] = {}
    order: list[str] = []
    display: dict[str, str] = {}
    for raw in text.splitlines():
        if not raw.strip():
            continue
        match = LINE_RE.match(raw.strip())
        if match is None:
            unparsed += 1
            continue
        parsed += 1
        for title in extract_titles(match.group("knowing")):
            key = " ".join(title.casefold().split())
            if key not in counts:
                counts[key] = 0
                order.append(key)
                display[key] = title
            elif title[:1].isupper() and not display[key][:1].isupper():
                display[key] = title
            counts[key] += 1

    emit("note", "parsed", str(parsed))
    ranked = sorted(order, key=lambda key: (-counts[key], order.index(key)))
    shown = ranked[: opts["top"]]
    emit("ok", "titles", str(len(order)))
    for key in shown:
        emit("ok", "title", f"{display[key]} ({counts[key]})")
    if unparsed:
        emit("warn", "unparsed", str(unparsed))
    if not order:
        emit("warn", "titles", "none")
    if len(order) > len(shown):
        emit("note", "shown", str(len(shown)))
    emit("next", "kept", "deduped")
    emit("next", "wrote", "nothing")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
