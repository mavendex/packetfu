"""Style draft for Actuate. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "Actuate",
    "cli": "actuate",
    "banner": "Simulate a pendulum, a lever, or a spring.",
    "summary": "Compute a pendulum period and swing, a lever's effort and mechanical advantage, or a spring-mass oscillation from numbers you supply.",
    "bounds": "This draft does not move a mechanism. The organ it describes is arithmetic on a model you name.",
    "arguments": [
        ["MODEL", "Which simulator to run: pendulum, lever, or spring."],
    ],
    "options": [
        ["--length M", "Pendulum length in meters."],
        ["--arms M", "Lever arms, effort then load, in meters."],
        ["--mass KG", "Bob or load mass in kilograms."],
        ["--stiff N", "Spring stiffness in newtons per meter."],
    ],
    "output": [
        ["note", "The model and the numbers you supplied."],
        ["ok", "A period, an effort and advantage, or an oscillation."],
        ["warn", "A number that makes the model swing hard or bind."],
        ["fail", "A missing number, or a model name this tool does not know."],
        ["next", "A reminder that no mechanism was moved."],
    ],
    "sample": [
        ["note", "model", "pendulum"],
        ["note", "length", "1.00 m"],
        ["ok", "period", "2.01 s"],
        ["ok", "swing", "4 cycles"],
        ["next", "moved", "nothing"],
    ],
    "example": "actuate --length 1.0 pendulum",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
