"""Style draft for MemeMorph. Help text, usage banner, and sample lines only."""

SPEC = {
    "name": "MemeMorph",
    "cli": "mememorph",
    "banner": "Lay your caption on an image you own.",
    "summary": "Read a local image and write a new image with the caption lines you pass. The source image stays as it is.",
    "bounds": "Reads and writes files you name on this machine. Does not fetch images.",
    "arguments": [
        ["FILE", "Path to an image you own on this machine."],
    ],
    "options": [
        ["--top TEXT", "Caption for the top of the image."],
        ["--bottom TEXT", "Caption for the bottom of the image."],
        ["--out PATH", "New image path. The source is not replaced."],
    ],
    "output": [
        ["note", "The source image and the top caption."],
        ["ok", "Image size and how many caption lines were set."],
        ["warn", "A caption long enough to crowd the picture."],
        ["fail", "The image is missing or the captions are both empty."],
        ["next", "The new image path that would be written."],
    ],
    "sample": [
        ["note", "source", "cat.png"],
        ["note", "top", "monday"],
        ["ok", "size", "800x600"],
        ["ok", "caption", "2 lines"],
        ["next", "wrote", "cat.meme.png"],
    ],
    "example": "mememorph --top monday --bottom again --out cat.meme.png cat.png",
}


if __name__ == "__main__":
    import cli_style_dressing as dressing

    raise SystemExit(dressing.present(SPEC))
