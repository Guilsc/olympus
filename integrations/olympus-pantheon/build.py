"""Build a standalone Hermes client plugin from a verified, local Pantheon release."""
import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
SOURCES = dict(zeus="olympus", hermes="caduceus", apollo="apollo", athena="athena",
               hephaestus="hephaestus", aphrodite="aphrodite", hestia="hestia", prometheus="helios")
PANTHEON = "01c7fd2a3a49337183fdff4e6b47c45693bf0c1863569a32a2b767f8ccdb31ab"


def build(path):
    source = pathlib.Path(path).read_bytes()
    if hashlib.sha256(source).hexdigest() != PANTHEON:
        raise ValueError("Expected the reviewed Pantheon 0.5.0 desktop/plugin.js")
    # Read the data only. Never import or evaluate the third-party module.
    items, _ = json.JSONDecoder().raw_decode(source.decode().split("const THEMES = ", 1)[1])
    data = {}
    for role, name in SOURCES.items():
        item, = [d for d in items if d["name"] == name]
        data[role] = dict(colors=item["colors"], terminal=item["terminal"],
                          hero=item["art"]["hero"], vars=item["vars"])
    license_text = (HERE / "PANTHEON-LICENSE.txt").read_text()
    body = (HERE / "client.js").read_text()
    assert body.count("/*PALETTES*/{}") == 1
    return "/* Palette and art from Adolanium/hermes-pantheon 0.5.0\n" + license_text + "*/\n" + body.replace(
        "/*PALETTES*/{}", json.dumps(data, separators=(",", ":")))


if __name__ == "__main__":
    sys.stdout.write(build(sys.argv[1]))
