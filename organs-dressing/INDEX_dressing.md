# Organ-tool dressing — batch 1

Style drafts for seventeen named Python tools. Help text, a one-line usage banner, and one output grammar. Nothing here is wired to a program that does the work.

## Search

Looked through this repo on `master`, including `lib/`, `examples/`, and `dressing-kit/`. Also looked through the idea-bank, skill-catalog, first-shift, shop-glide, and dressing branches. No organs tools are present, and none of the seventeen names exist as programs. These files are the drafts anyway.

## What a draft is

Each `Name_dressing.py` holds a `SPEC` and can print three views:

| Command | Prints |
|---------|--------|
| `python3 organs-dressing/DataDigger_dressing.py` | `--help` |
| `python3 organs-dressing/DataDigger_dressing.py --banner` | the one-line usage banner |
| `python3 organs-dressing/DataDigger_dressing.py --sample` | banner plus sample records |

`--plain` forces the words without color. `--color` forces color. `NO_COLOR` is honored. The same words are used either way.

`python3 organs-dressing/cli_style_dressing.py --check` checks every draft against the grammar below.

## One-line usage banner

```
{Name} — {phrase ending in a period.}
```

The banner is the first line of `--help` and the only line printed by `--banner`. It stays on one line, at most 78 characters. The separator is an em dash.

## Output grammar

Every later line has the same shape:

```
  {kind:<4}  {key:<12}  {value}
```

| Kind | Use |
|------|-----|
| `note` | Context the operator supplied |
| `ok` | A count or a check that passed |
| `warn` | A gap the operator may care about |
| `fail` | A stop, with a reason |
| `next` | A local path or a note about what was left untouched |

No other kind. No progress bars, tables, or art. Color, when it is on, paints the banner and the kind word only: gold for the banner and `ok`, yellow for `warn`, magenta for `fail`, dim for `note` and `next`.

## The seventeen

| Name | Banner |
|------|--------|
| DataDigger | Name the columns and the gaps in a table you already hold. |
| Visualize | Draw a local table as a chart file you name. |
| Analyze | Count a local table into a few plain lines. |
| TrainMaster | Fit a small model to a labeled table you hold. |
| ModelMender | Read a model file you hold and name what is missing. |
| AIAdvisor | Offer three edits on a note you wrote. |
| SecureSentry | List sensors this machine reports as open. |
| Certifier | Print the dates on a certificate file you hold. |
| LinguaLyrics | Count lines and stresses in words you supply. |
| ToneTuner | Shift a draft you wrote toward a tone you name. |
| TranslateMaster | Translate text you supply and mark unsure lines. |
| RoverRanger | Map the files in a folder you name. |
| ControlMaster | Print status for jobs listed in a file you wrote. |
| Actuate | Show the next unchecked line of a checklist you wrote. |
| MemeMorph | Lay your caption on an image you own. |
| JokeJester | Print one original short joke in a register you name. |
| TriviaTitan | Ask the next question from a trivia file you wrote. |

## Fence

Additive files only. No existing PacketFu behavior is changed. The drafts do not read data, train, listen, scan, issue certificates, or run checklist lines. SecureSentry talks about this machine only. RoverRanger stays inside a directory you name. ControlMaster reads a list you wrote and does not start or stop anything. Actuate shows a checklist line and does not execute it. Certifier reads dates and does not issue certificates.

Ready for Muse's registrar check. Not merged. Not published.
