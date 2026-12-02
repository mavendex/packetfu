"""Shared terminal dressing for the organ-tool style drafts.

Style only. This module formats a one-line usage banner, ``--help`` text,
and sample output lines. It does not read the operator's files, open a
socket, train a model, or run a command.

Record grammar (every tool, every line after the banner)::

    {banner}
      {kind:<4}  {key:<12}  {value}

Kinds are a closed set: note, ok, warn, fail, next.
"""

from __future__ import annotations

import importlib.util
import os
import sys
import textwrap
from pathlib import Path

KINDS = ("note", "ok", "warn", "fail", "next")
FOOTER = "Maven Dex Corps · style draft · unwired"
FLAG_WIDTH = 18
HELP_WIDTH = 78
BANNER_LIMIT = 78
KEY_LIMIT = 12
VALUE_LIMIT = 48

# 16-color accents, readable on light and dark terminals.
# gold -> bold yellow, phantom -> magenta, mist -> dim.
_GOLD = "\033[1;33m"
_WARN = "\033[33m"
_FAIL = "\033[35m"
_DIM = "\033[2m"
_BOLD = "\033[1m"
_RESET = "\033[0m"

COMMON_OPTIONS = (
    ("-h, --help", "Show this help and exit."),
    ("--plain", "Print the same lines without color."),
    ("--banner", "Print only the one-line usage banner."),
)

REQUIRED = (
    "name",
    "cli",
    "banner",
    "summary",
    "bounds",
    "arguments",
    "options",
    "output",
    "sample",
    "example",
)


def _paint(text: str, code: str, *, color: bool) -> str:
    if not color:
        return text
    return f"{code}{text}{_RESET}"


def usage_banner(spec: dict) -> str:
    """Return the one-line usage banner: ``Name — phrase.``"""
    return f"{spec['name']} — {spec['banner']}"


def format_line(kind: str, key: str, value: str, *, color: bool = False) -> str:
    """Format one output record. ``kind`` must be in the closed set."""
    if kind not in KINDS:
        raise ValueError(f"unknown kind {kind!r}")
    kind_code = {
        "note": _DIM,
        "ok": _GOLD,
        "warn": _WARN,
        "fail": _FAIL,
        "next": _DIM,
    }[kind]
    shown_kind = _paint(f"{kind:<4}", kind_code, color=color)
    shown_key = _paint(f"{key:<{KEY_LIMIT}}", _DIM, color=color)
    return f"  {shown_kind}  {shown_key}  {value}"


def render_banner(spec: dict, *, color: bool = False) -> str:
    return _paint(usage_banner(spec), _GOLD, color=color)


def render_sample(spec: dict, *, color: bool = False) -> str:
    lines = [render_banner(spec, color=color)]
    for kind, key, value in spec["sample"]:
        lines.append(format_line(kind, key, value, color=color))
    return "\n".join(lines)


def _hanging(flag: str, desc: str) -> str:
    gutter = FLAG_WIDTH + 4
    width = HELP_WIDTH - gutter
    wrapped = textwrap.wrap(desc, width=width) or [""]
    rows = [f"  {flag:<{FLAG_WIDTH}}  {wrapped[0]}"]
    pad = " " * gutter
    rows.extend(pad + extra for extra in wrapped[1:])
    return "\n".join(rows)


def _paragraph(text: str) -> str:
    return textwrap.fill(text, width=HELP_WIDTH)


def render_help(spec: dict, *, color: bool = False) -> str:
    """Render clean ``--help`` text. Color never changes the words."""
    positional = " ".join(name for name, _desc in spec["arguments"])
    usage = f"{spec['cli']} [OPTIONS]"
    if positional:
        usage = f"{usage} {positional}"

    sections: list[str] = [
        render_banner(spec, color=color),
        "",
        _paragraph(spec["summary"]),
        "",
        _paragraph(spec["bounds"]),
        "",
        _paint("usage:", _BOLD, color=color),
        f"  {usage}",
    ]

    if spec["arguments"]:
        sections.append("")
        sections.append(_paint("arguments:", _BOLD, color=color))
        for name, desc in spec["arguments"]:
            sections.append(_hanging(name, desc))

    sections.append("")
    sections.append(_paint("options:", _BOLD, color=color))
    for flag, desc in COMMON_OPTIONS + tuple(spec["options"]):
        sections.append(_hanging(flag, desc))

    sections.append("")
    sections.append(_paint("output:", _BOLD, color=color))
    for kind, desc in spec["output"]:
        sections.append(_hanging(kind, desc))

    sections.append("")
    sections.append(_paint("example:", _BOLD, color=color))
    sections.append(f"  {spec['example']}")

    sections.append("")
    sections.append(_paint("sample:", _BOLD, color=color))
    for line in render_sample(spec, color=False).splitlines():
        sections.append(f"  {line}")

    sections.append("")
    sections.append(_paint(FOOTER, _DIM, color=color))
    return "\n".join(sections)


def validate(spec: dict) -> list[str]:
    """Return style errors for one draft. Empty means the draft is consistent."""
    errors: list[str] = []
    missing = [key for key in REQUIRED if key not in spec]
    if missing:
        return [f"missing {', '.join(missing)}"]

    name = spec["name"]
    banner = spec["banner"]
    line = usage_banner(spec)
    if not isinstance(name, str) or not name[:1].isupper() or not name.isalpha():
        errors.append("name must be CamelCase letters")
    if spec["cli"] != name.lower():
        errors.append("cli must be the lowercased name")
    if not isinstance(banner, str) or "\n" in banner or banner != banner.strip():
        errors.append("banner phrase must be one trimmed line")
    elif not banner.endswith("."):
        errors.append("banner phrase must end with a period")
    if "\n" in line:
        errors.append("usage banner must be one line")
    if len(line) > BANNER_LIMIT:
        errors.append(f"usage banner is {len(line)} chars; limit is {BANNER_LIMIT}")

    for field in ("summary", "bounds"):
        text = spec[field]
        if not isinstance(text, str) or not text.strip() or "\n" in text:
            errors.append(f"{field} must be one paragraph")

    reserved = {"-h", "--help", "--plain", "--banner", "--color", "--sample"}
    for flag, desc in spec["options"]:
        head = flag.split()[0]
        if head in reserved:
            errors.append(f"option {head} is reserved by the dressing")
        if not desc.endswith("."):
            errors.append(f"option {flag} description must end with a period")
        if len(flag) > FLAG_WIDTH:
            errors.append(f"option {flag} exceeds the flag column")

    for name_arg, desc in spec["arguments"]:
        if name_arg != name_arg.upper() or not name_arg.isalpha():
            errors.append(f"argument {name_arg} must be uppercase letters")
        if not desc.endswith("."):
            errors.append(f"argument {name_arg} description must end with a period")

    kinds = [kind for kind, _desc in spec["output"]]
    if tuple(kinds) != KINDS:
        errors.append("output glossary must list note, ok, warn, fail, next in that order")
    for _kind, desc in spec["output"]:
        if not desc.endswith("."):
            errors.append("output descriptions must end with a period")

    if not spec["sample"]:
        errors.append("sample must show at least one record")
    for kind, key, value in spec["sample"]:
        if kind not in KINDS:
            errors.append(f"sample kind {kind!r} is outside the closed set")
        if not isinstance(key, str) or len(key) > KEY_LIMIT or not key.replace("-", "").isalnum():
            errors.append(f"sample key {key!r} must be a short token")
        if not isinstance(value, str) or "\n" in value or not value.strip():
            errors.append("sample value must be one non-empty line")
        elif len(value) > VALUE_LIMIT:
            errors.append(f"sample value {value!r} exceeds {VALUE_LIMIT} chars")

    example = spec["example"]
    if not isinstance(example, str) or "\n" in example or not example.startswith(spec["cli"] + " "):
        errors.append("example must be one line starting with the cli name")

    plain_help = render_help(spec, color=False)
    plain_sample = render_sample(spec, color=False)
    if "\033" in plain_help or "\033" in plain_sample:
        errors.append("plain rendering leaked color codes")
    if not plain_help.startswith(line):
        errors.append("help must open with the usage banner")
    if not plain_sample.startswith(line):
        errors.append("sample must open with the usage banner")
    if FOOTER not in plain_help:
        errors.append("help must close with the dressing footer")
    return errors


def _load_spec(path: Path) -> dict:
    spec_loader = importlib.util.spec_from_file_location(path.stem, path)
    if spec_loader is None or spec_loader.loader is None:
        raise ImportError(f"cannot load {path.name}")
    module = importlib.util.module_from_spec(spec_loader)
    spec_loader.loader.exec_module(module)
    draft = getattr(module, "SPEC", None)
    if not isinstance(draft, dict):
        raise TypeError(f"{path.name} has no SPEC dict")
    return draft


def _source_errors(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    banned = (
        "subprocess",
        "socket",
        "urllib",
        "requests",
        "ctypes",
        "pickle",
        "os.system",
        "eval(",
        "exec(",
        "shutil",
        "open(",
    )
    errors = []
    for token in banned:
        if token in text:
            errors.append(f"{path.name} contains {token}; dressing files do not act")
    if "import " in text.replace("import cli_style_dressing as dressing", ""):
        errors.append(f"{path.name} imports more than the dressing presenter")
    return errors


def check_folder(folder: Path | None = None) -> tuple[list[str], int]:
    """Validate every sibling ``*_dressing.py`` tool draft."""
    folder = folder or Path(__file__).resolve().parent
    errors: list[str] = []
    paths = sorted(
        path
        for path in folder.glob("*_dressing.py")
        if path.name != Path(__file__).name
    )
    seen: list[str] = []
    for path in paths:
        errors.extend(_source_errors(path))
        try:
            draft = _load_spec(path)
        except (ImportError, OSError, TypeError, AttributeError) as exc:
            errors.append(f"{path.name}: {exc}")
            continue
        expected = f"{draft.get('name', '')}_dressing.py"
        if path.name != expected:
            errors.append(f"{path.name} must be named {expected}")
        for item in validate(draft):
            errors.append(f"{path.name}: {item}")
        seen.append(str(draft.get("name", "")))
    if len(seen) != len(set(seen)):
        errors.append("duplicate tool names")
    return errors, len(seen)


def present(spec: dict, argv: list[str] | None = None) -> int:
    """Print help, the usage banner, or the sample. Style preview only."""
    problems = validate(spec)
    if problems:
        for item in problems:
            print(format_line("fail", "draft", item), file=sys.stderr)
        return 2

    if argv is None:
        argv = sys.argv[1:]
    color = sys.stdout.isatty() and os.environ.get("NO_COLOR") is None
    if "--plain" in argv:
        color = False
    if "--color" in argv:
        color = True
    args = [arg for arg in argv if arg not in ("--plain", "--color")]

    if not args or args in (["-h"], ["--help"]):
        print(render_help(spec, color=color))
        return 0
    if args == ["--banner"]:
        print(render_banner(spec, color=color))
        return 0
    if args == ["--sample"]:
        print(render_sample(spec, color=color))
        return 0

    print(
        format_line("fail", "flag", "use --help, --banner, or --sample"),
        file=sys.stderr,
    )
    return 2


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    if argv not in ([], ["--check"], ["--plain", "--check"], ["--check", "--plain"]):
        print(
            format_line("fail", "flag", "use --check"),
            file=sys.stderr,
        )
        return 2
    errors, count = check_folder()
    if errors:
        for item in errors:
            print(format_line("fail", "draft", item), file=sys.stderr)
        return 1
    print("cli_style — Checked the organ-tool dressing drafts.")
    print(format_line("note", "tools", str(count)))
    print(format_line("ok", "banners", str(count)))
    print(format_line("ok", "help", str(count)))
    print(format_line("ok", "samples", str(count)))
    print(format_line("next", "hand", "Muse registrar"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
