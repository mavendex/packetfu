"""Style draft for TrainMaster. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "TrainMaster",
    "cli": "trainmaster",
    "banner": "Fit a small model to a labeled table you hold.",
    "summary": "Read a local table, use one column as the label, and write a model file you name.",
    "bounds": "Trains only on the file you pass. Does not upload the table or the model.",
    "arguments": [
        ["FILE", "Path to a labeled CSV or JSON table on this machine."],
    ],
    "options": [
        ["--target COLUMN", "Label column to fit."],
        ["--out PATH", "Model file to write on this machine."],
    ],
    "output": [
        ["note", "The table and the label column you named."],
        ["ok", "Rows used to fit, and rows held back."],
        ["warn", "A label that appears too rarely to trust."],
        ["fail", "The file or the label column is missing."],
        ["next", "The model path that would be written."],
    ],
    "sample": [
        ["note", "source", "reviews.csv"],
        ["note", "target", "label"],
        ["ok", "rows", "800"],
        ["ok", "held", "160"],
        ["warn", "rare", "spam (14)"],
        ["next", "wrote", "reviews.model"],
    ],
    "example": "trainmaster --target label --out reviews.model reviews.csv",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
