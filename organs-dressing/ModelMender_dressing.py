"""Style draft for ModelMender. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "ModelMender",
    "cli": "modelmender",
    "banner": "Read a model file you hold and name what is missing.",
    "summary": "Open a local model or its card and report the task, the inputs, and any missing field.",
    "bounds": "Reads files you pass. Does not download weights and does not change the model.",
    "arguments": [
        ["FILE", "Path to a model file or a model card on this machine."],
    ],
    "options": [
        ["--card PATH", "Sidecar card to read beside the model."],
    ],
    "output": [
        ["note", "The model file you named."],
        ["ok", "The task and the input fields that are present."],
        ["warn", "A card field that is blank."],
        ["fail", "The file is missing or is not a model card."],
        ["next", "The card path a later hand could fill."],
    ],
    "sample": [
        ["note", "source", "reviews.model"],
        ["ok", "task", "label"],
        ["ok", "inputs", "text"],
        ["warn", "missing", "trained-on date"],
        ["next", "card", "reviews.model.card"],
    ],
    "example": "modelmender --card reviews.model.card reviews.model",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
