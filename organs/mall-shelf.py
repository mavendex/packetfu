#!/usr/bin/env python3
"""mall-shelf — one self-contained HTML page of organs.

House draft name: MallShelf. Python standard library, plus the house
presenter for the record grammar. Reads a local list. Writes one local
HTML file. Sends nothing. Every price is the word blank.
"""

from __future__ import annotations

import html
import importlib.util
import os
import re
import sys
import textwrap
from pathlib import Path

EXPECTED = 23
NAME_COLUMN = {"name", "organ", "organs", "tool", "title"}
LINE_COLUMN = {
    "line",
    "liner",
    "one-liner",
    "oneliner",
    "one liner",
    "description",
    "does",
    "summary",
    "about",
}
PRICE_COLUMN = {"price", "prices", "cost", "costs", "sku", "fee", "fees"}
HEADER_WORDS = NAME_COLUMN | LINE_COLUMN | PRICE_COLUMN | {"#", "n", "number"}
PRICE_RE = re.compile(
    r"^(?:(?:usd|us\$|\$|€|£)\s*)?\d+(?:[.,]\d+)?(?:\s*(?:usd|dollars|eur|gbp))?$",
    re.IGNORECASE,
)
SEP_RE = re.compile(r":?-{3,}:?")


def load_house():
    folder = Path(__file__).resolve().parent.parent / "organs-dressing"
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))
    import cli_style_dressing as dressing

    spec_path = folder / "MallShelf_dressing.py"
    loader = importlib.util.spec_from_file_location("MallShelf_dressing", spec_path)
    if loader is None or loader.loader is None:
        raise ImportError(f"cannot load {spec_path}")
    module = importlib.util.module_from_spec(loader)
    loader.loader.exec_module(module)
    return dressing, module.SPEC


def find_organs_md() -> Path | None:
    starts = [Path.cwd().resolve(), Path(__file__).resolve().parent]
    seen: set[Path] = set()
    for start in starts:
        for folder in [start, *start.parents]:
            if folder in seen:
                continue
            seen.add(folder)
            candidate = folder / "ORGANS.md"
            if candidate.is_file():
                return candidate
            if (folder / ".git").is_dir():
                break
    return None


def is_separator(cells: list[str]) -> bool:
    body = [cell.replace(" ", "") for cell in cells if cell.strip()]
    return bool(body) and all(SEP_RE.fullmatch(cell) for cell in body)


def split_pair(line: str) -> tuple[str, str] | None:
    if "|" in line:
        name, desc = line.split("|", 1)
        return name.strip(), desc.strip()
    if " — " in line:
        name, desc = line.split(" — ", 1)
        return name.strip(), desc.strip()
    if " - " in line:
        name, desc = line.split(" - ", 1)
        if 1 <= len(name.split()) <= 4 and len(name) <= 40 and "." not in name:
            return name.strip(), desc.strip()
    return None


def scrub_price(description: str) -> tuple[str, bool]:
    text = description.strip()
    if text and PRICE_RE.fullmatch(text):
        return "", True
    return text, False


def parse_table(lines: list[str]) -> tuple[list[tuple[str, str]], dict]:
    rows: list[list[str]] = []
    for line in lines:
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [cell.strip() for cell in stripped.strip("|").split("|")]
        if is_separator(cells):
            continue
        rows.append(cells)
    info = {"price_column": False, "skipped": 0, "prices_dropped": 0}
    if not rows:
        return [], info
    header = [cell.casefold() for cell in rows[0]]
    has_header = any(cell in HEADER_WORDS for cell in header)
    if has_header:
        name_i = next((i for i, cell in enumerate(header) if cell in NAME_COLUMN), 0)
        line_i = next((i for i, cell in enumerate(header) if cell in LINE_COLUMN), None)
        if line_i is None:
            line_i = 1 if len(header) > 1 else 0
        info["price_column"] = any(cell in PRICE_COLUMN for cell in header)
        body = rows[1:]
    else:
        name_i = 0
        line_i = 1 if len(rows[0]) > 1 else 0
        body = rows
    items: list[tuple[str, str]] = []
    for row in body:
        name = row[name_i].strip() if name_i < len(row) else ""
        if line_i == name_i:
            desc = ""
        else:
            desc = row[line_i].strip() if line_i < len(row) else ""
        if not name:
            info["skipped"] += 1
            continue
        desc, dropped = scrub_price(desc)
        if dropped:
            info["prices_dropped"] += 1
        items.append((name, desc))
    return items, info


def parse_plain(lines: list[str]) -> tuple[list[tuple[str, str]], dict]:
    items: list[tuple[str, str]] = []
    info = {"price_column": False, "skipped": 0, "prices_dropped": 0}
    for raw in lines:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith(("- ", "* ")):
            line = line[2:].strip()
        pair = split_pair(line)
        if pair is None:
            info["skipped"] += 1
            continue
        name, desc = pair
        if not name:
            info["skipped"] += 1
            continue
        desc, dropped = scrub_price(desc)
        if dropped:
            info["prices_dropped"] += 1
        items.append((name, desc))
    return items, info


def load_list(path: Path) -> tuple[list[tuple[str, str]], dict]:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    content = [
        line.strip()
        for line in lines
        if line.strip() and not line.strip().startswith("#")
    ]
    if any(line.startswith("|") for line in content):
        return parse_table(lines)
    return parse_plain(lines)


def dedupe(items: list[tuple[str, str]]) -> tuple[list[tuple[str, str]], int]:
    seen: set[str] = set()
    kept: list[tuple[str, str]] = []
    duplicates = 0
    for name, desc in items:
        key = " ".join(name.casefold().split())
        if key in seen:
            duplicates += 1
            continue
        seen.add(key)
        kept.append((" ".join(name.split()), " ".join(desc.split())))
    return kept, duplicates


def render_page(items: list[tuple[str, str]]) -> str:
    count = len(items)
    if count == EXPECTED:
        tally = f"{count} organs."
    else:
        tally = f"{count} organs. The house shelf is {EXPECTED}."
    cards = []
    for name, desc in items:
        line = html.escape(desc) if desc else ""
        cards.append(
            "\n".join(
                [
                    '<article class="organ">',
                    f"  <h2>{html.escape(name)}</h2>",
                    f'  <p class="line">{line}</p>',
                    '  <p class="price"><span class="label">Price</span> '
                    '<span class="value">blank</span></p>',
                    "</article>",
                ]
            )
        )
    body = "\n".join(cards)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Maven Dex Corps — Shelf</title>
<style>
  :root {{
    --obsidian: #0c0614;
    --violet: #2a1240;
    --phantom: #e056a8;
    --gold: #d4af5a;
    --ivory: #f3ebe0;
    --mist: #c9b8d4;
    --line: rgba(240, 208, 128, 0.18);
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background:
      radial-gradient(ellipse at top, rgba(212, 175, 90, 0.16), transparent 42%),
      var(--obsidian);
    color: var(--ivory);
    font-family: "Avenir Next", "Segoe UI", sans-serif;
    line-height: 1.5;
  }}
  main {{
    width: min(880px, calc(100% - 2rem));
    margin: 0 auto;
    padding: 3rem 0 4rem;
  }}
  .eyebrow {{
    margin: 0;
    color: var(--gold);
    letter-spacing: 0.18em;
    text-transform: uppercase;
    font-size: 0.75rem;
  }}
  h1 {{
    margin: 0.3rem 0 0.6rem;
    font-family: Palatino, Georgia, serif;
    font-weight: 500;
    font-size: 3rem;
  }}
  .lede {{
    margin: 0 0 1.8rem;
    color: var(--mist);
    max-width: 38rem;
  }}
  .shelf {{
    display: grid;
    gap: 0.9rem;
  }}
  .organ {{
    padding: 1rem 1.1rem 0.9rem;
    background: rgba(22, 10, 34, 0.92);
    border: 1px solid var(--line);
    border-radius: 14px;
  }}
  h2 {{
    margin: 0;
    font-family: Palatino, Georgia, serif;
    font-size: 1.45rem;
    font-weight: 500;
  }}
  .line {{
    margin: 0.35rem 0 0.7rem;
    color: var(--mist);
  }}
  .price {{
    margin: 0;
    color: var(--gold);
    font-size: 0.85rem;
    letter-spacing: 0.04em;
  }}
  .label {{
    text-transform: uppercase;
    letter-spacing: 0.14em;
    font-size: 0.68rem;
    margin-right: 0.45rem;
  }}
  footer {{
    margin-top: 1.6rem;
    color: var(--mist);
    font-size: 0.9rem;
  }}
</style>
</head>
<body>
<main>
  <p class="eyebrow">Maven Dex Corps</p>
  <h1>The shelf</h1>
  <p class="lede">{html.escape(tally)} One line each. Every price is blank. Pricing is the owner's word alone.</p>
  <div class="shelf">
{body}
  </div>
  <footer>Nothing on this page was sent anywhere.</footer>
</main>
</body>
</html>
"""


def parse_args(argv: list[str]) -> tuple[dict | None, str]:
    opts = {
        "plain": False,
        "color": False,
        "banner": False,
        "help": False,
        "replace": False,
        "out": None,
        "list": None,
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
        elif arg == "--replace":
            opts["replace"] = True
        elif arg == "--out":
            if i + 1 >= len(argv) or argv[i + 1].startswith("-"):
                return None, "--out needs a path"
            opts["out"] = argv[i + 1]
            i += 1
        elif arg.startswith("-"):
            return None, "use --help, --banner, --out, or a list path"
        elif opts["list"] is None:
            opts["list"] = arg
        else:
            return None, "pass one list file"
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
    print("  mall-shelf --out PATH [LIST]")
    print()
    print("options:")
    print("  -h, --help          Show this help and exit.")
    print("  --plain             Print the same lines without color.")
    print("  --banner            Print only the one-line usage banner.")
    print("  --out PATH          Where to write the HTML page.")
    print("  --replace           Overwrite --out when that file is already there.")
    print()
    print("A list line is name|one-liner. A markdown table is read the same way.")
    print("A price column in that table is ignored. The page price is blank.")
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

    def emit(kind: str, key: str, value: str) -> None:
        print(dressing.format_line(kind, key, value, color=color))

    if opts["help"]:
        print_help(dressing, spec, color=color)
        return 0
    if opts["banner"]:
        if opts["list"] is not None or opts["out"] is not None:
            print(
                dressing.format_line("fail", "flag", "use --banner alone"),
                file=sys.stderr,
            )
            return 2
        print(dressing.render_banner(spec, color=color))
        return 0
    if opts["out"] is None:
        print(dressing.format_line("fail", "flag", "pass --out"), file=sys.stderr)
        return 2

    if opts["list"] is not None:
        source = Path(opts["list"])
        source_label = opts["list"]
    else:
        found = find_organs_md()
        if found is None:
            print(dressing.render_banner(spec, color=color))
            emit("fail", "source", "ORGANS.md missing")
            return 1
        source = found
        source_label = "ORGANS.md"

    print(dressing.render_banner(spec, color=color))
    emit("note", "source", source_label)
    if not source.is_file():
        emit("fail", "source", "missing")
        return 1
    try:
        items, info = load_list(source)
    except UnicodeDecodeError:
        emit("fail", "encoding", "not utf-8")
        return 1
    items, duplicates = dedupe(items)
    if info["price_column"]:
        emit("note", "column", "price ignored")
    if info["prices_dropped"]:
        emit("warn", "price", f"dropped {info['prices_dropped']}")
    if not items:
        emit("fail", "organs", "none")
        return 1

    out = Path(opts["out"])
    if out.exists() and not opts["replace"]:
        emit("fail", "page", "already there")
        return 1
    if not out.parent.exists():
        emit("fail", "page", "folder missing")
        return 1
    page = render_page(items)
    out.write_text(page, encoding="utf-8")
    emit("ok", "organs", str(len(items)))
    emit("ok", "page", opts["out"])
    if len(items) != EXPECTED:
        emit("warn", "count", f"{len(items)} (want {EXPECTED})")
    if info["skipped"]:
        emit("warn", "skipped", str(info["skipped"]))
    if duplicates:
        emit("warn", "duplicate", str(duplicates))
    emit("next", "price", "blank")
    emit("next", "sent", "nothing")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
