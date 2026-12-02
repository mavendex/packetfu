"""Style draft for Certifier. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "Certifier",
    "cli": "certifier",
    "banner": "Check a host certificate and a file sha256.",
    "summary": "Verify the TLS certificate a host presents: issuer, expiry, and whether it is currently valid. Also print the sha256 of files you name.",
    "bounds": "This draft does not connect or hash a file. The organ it describes does not issue certificates and does not change trust stores.",
    "arguments": [
        ["HOST", "The host whose certificate to verify."],
    ],
    "options": [
        ["--port N", "TLS port on that host. Default: 443."],
        ["--file PATH", "A file whose sha256 to print. May be repeated."],
    ],
    "output": [
        ["note", "The host and the port."],
        ["ok", "Issuer, expiry, validity, or a file hash."],
        ["warn", "A certificate that expires soon."],
        ["fail", "A certificate that is not currently valid, or a hash that does not match."],
        ["next", "A reminder that nothing was issued."],
    ],
    "sample": [
        ["note", "host", "shop.example:443"],
        ["ok", "issuer", "House CA"],
        ["ok", "expires", "2027-04-01"],
        ["ok", "valid", "yes"],
        ["ok", "sha256", "notes.txt hashed"],
        ["next", "issued", "nothing"],
    ],
    "example": "certifier --file notes.txt shop.example",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
