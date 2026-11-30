# Organ-tool dressing

Style drafts for the named Python tools. Help text, a one-line usage banner, and one output grammar. Two of the names are also programs: `organs/sparks-to-slate.py` and `organs/mall-shelf.py`.

## Batch 1

Seventeen drafts were written from the tool names. The search note is the record of that pass.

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

## The nineteen

| Name | Banner |
|------|--------|
| DataDigger | Name the columns and the gaps in a table you already hold. |
| Visualize | Draw a local table as a chart file you name. |
| Analyze | Count a local table into a few plain lines. |
| TrainMaster | Fit a small model to a labeled table you hold. |
| ModelMender | Read a model file you hold and name what is missing. |
| AIAdvisor | Lay out a decision and leave the choice blank. |
| SecureSentry | Report listening ports, file modes, and services. |
| Certifier | Check a host certificate and a file sha256. |
| LinguaLyrics | Count lines and stresses in words you supply. |
| ToneTuner | Shift a draft you wrote toward a tone you name. |
| TranslateMaster | Translate text you supply and mark unsure lines. |
| RoverRanger | Simulate F, B, L, and R on a grid with obstacles. |
| ControlMaster | Show unit state and whether named processes live. |
| Actuate | Simulate a pendulum, a lever, or a spring. |
| MemeMorph | Lay your caption on an image you own. |
| JokeJester | Print one original short joke in a register you name. |
| TriviaTitan | Ask the next question from a trivia file you wrote. |
| SparksToSlate | Pull book-title candidates from a knowings log. |
| MallShelf | Write one shelf page and leave every price blank. |

## Batch 2

Six drafts were rewritten so the words match the organs, not the guess from the name: SecureSentry, RoverRanger, Actuate, AIAdvisor, Certifier, and ControlMaster. The record grammar and `cli_style_dressing.py` are unchanged.

Those six are still drafts. Their programs are not in this repo. The drafts only print help, a banner, and a sample.

Two programs were added, each with a draft. The presenter requires a letter-only CamelCase name, so the draft names are SparksToSlate and MallShelf. The program files keep the hyphenated names.

| Program | Draft | Does |
|---------|--------|------|
| `organs/sparks-to-slate.py` | SparksToSlate | Reads a knowings log (`[date] CURSOR = n \| KNOWING = text`), pulls candidate book titles, collapses repeats, prints the top ones. |
| `organs/mall-shelf.py` | MallShelf | Writes one self-contained HTML page from `ORGANS.md` when that file is in the repo, otherwise from a `name\|one-liner` file. |

`ORGANS.md` was not in this repo. The page lists every organ in the file it reads. When that count is not 23, the program says so. A price column in the source is ignored. Every price on the page is the word blank.

## Fence

Additive files only. No existing PacketFu behavior is changed. The dressing files do not read data, train, listen, scan, issue certificates, restart units, or run a simulator. They print help, a banner, and a sample.

SecureSentry, as described, is a read-only report of this machine: listening ports, modes on `.ssh`, `.gnupg`, and `.aws`, world-writable files, and house service state. RoverRanger simulates F, B, L, and R on a grid with obstacle cells and does not touch hardware. Actuate simulates a pendulum, a lever, or a spring. AIAdvisor lays out options, risks, costs, and house evidence, and leaves the recommendation blank. Certifier checks a host certificate for issuer, expiry, and validity, and a file sha256, and does not issue certificates. ControlMaster shows systemd unit state and named-process liveness, and is read-only unless the operator passes the restart flag.

sparks-to-slate reads a local log and writes nothing. mall-shelf writes one local HTML file. Prices on that page are blank. Nothing is sent anywhere.

Ready for Muse's registrar check. Not merged. Not published.
