"""Style draft for Certifier. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "Certifier",
    "cli": "certifier",
    "banner": "Print the dates on a certificate file you hold.",
    "summary": "Read a local certificate and print its subject, the not-before date, and the not-after date.",
    "bounds": "Reads files you pass. Does not issue certificates and does not change trust stores.",
    "arguments": [
        ["FILE", "Path to a certificate file on this machine."],
    ],
    "options": [
        ["--issuer PATH", "A second certificate file to name as the claimed issuer."],
    ],
    "output": [
        ["note", "The certificate file you named."],
        ["ok", "Subject and a date that is still comfortable."],
        ["warn", "A not-after date that is close."],
        ["fail", "The file is missing or is not a certificate."],
        ["next", "The issuer file, when you named one."],
    ],
    "sample": [
        ["note", "source", "site.pem"],
        ["ok", "subject", "site.example"],
        ["ok", "not-before", "2026-01-01"],
        ["warn", "not-after", "2026-12-01 (soon)"],
        ["next", "issuer", "unnamed"],
    ],
    "example": "certifier --issuer ca.pem site.pem",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
