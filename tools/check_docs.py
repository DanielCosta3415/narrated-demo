"""Offline checks for repository documentation and the packaged skill."""
import html
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/narrated-demo"
SKILL = PLUGIN / "skills/narrated-demo"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def check_links():
    pages = [*ROOT.glob("*.md"), *(ROOT / "docs").rglob("*.md"),
             *(PLUGIN / "skills").rglob("*.md")]
    count = 0
    for page in pages:
        for match in re.finditer(r"\]\((<[^>]+>|[^\s)]+)", page.read_text(encoding="utf-8")):
            url = urlsplit(match[1].strip("<>"))
            if url.scheme or url.netloc or not url.path:
                continue
            target = (page.parent / unquote(url.path)).resolve()
            require(target.is_relative_to(ROOT) and target.exists(),
                    f"{page.relative_to(ROOT)}: broken local link {match[1]}")
            count += 1
    print(f"{len(pages)} Markdown files, {count} inline local paths")


def check_manifests():
    market = read(ROOT / ".agents/plugins/marketplace.json")
    plugin = read(PLUGIN / "plugin.json")
    entries = [p for p in market["plugins"] if p["name"] == plugin["name"]]
    require(len(entries) == 1 and plugin["name"] == PLUGIN.name, "Plugin identity mismatch")
    source = entries[0]["source"]
    require(source["source"] == "local" and (ROOT / source["path"]).resolve() == PLUGIN,
            "Marketplace plugin path mismatch")
    onboarding = PLUGIN / plugin["extensions"]["com.openai"]["onboardingSkill"]
    require(onboarding.resolve().is_relative_to(PLUGIN) and onboarding.is_file(),
            "Missing onboarding skill")
    deps = PLUGIN / "dependencies"
    packages = read(deps / "package-lock.json")["packages"]
    declared = read(deps / "package.json")["dependencies"]
    require(packages[""]["dependencies"] == declared and
            packages["node_modules/playwright"]["version"] == declared["playwright"],
            "Playwright lock mismatch")


def check_examples():
    # Use the same contracts as build without opening Chromium or media files.
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(SKILL / "scripts"))
    import pipeline

    assets = SKILL / "assets"
    project = read(assets / "project.example.json")
    config = pipeline.load_config(assets / "config.example.json")
    require(project["schema_version"] == 1 and
            all(project[k] == config[k] for k in ("project", "module", "voice")),
            "Example project and config disagree")
    pipeline.profile(config)
    # The fixture plan has three steps. This verifies indices, not a recording.
    config["units"] = assets / "units.example.json"
    pipeline.units(config, {"steps": [{}, {}, {}]})


def check_map(name):
    path = ROOT / "docs/atlas" / f"{name}.json"
    data = read(path)
    page = html.unescape(path.with_suffix(".html").read_text(encoding="utf-8"))
    require(data["schema_version"] == 1 and data["diagram_type"] == "sequence" and
            data["meta"]["output"] == f"{name}.html" and data["meta"]["title"] in page,
            f"{name}: inconsistent diagram metadata")
    ids = {p["id"] for p in data["participants"]}
    require(len(ids) == len(data["participants"]) and data["messages"],
            f"{name}: duplicate participants or no messages")
    expected = []
    for m in data["messages"]:
        require({m["from"], m["to"]} <= ids, f"{name}: unknown participant in {m['id']}")
        expected.append((m["from"], m["to"], m["label"], m["id"]))
    rendered = re.findall(r'data-edge-from="([^"]+)" data-edge-to="([^"]+)" '
                          r'data-edge-label="([^"]+)" [^>]*?data-edge-id="([^"]+)"', page)
    require(rendered == expected, f"{name}: regenerate HTML from JSON")


if __name__ == "__main__":
    check_links()
    check_manifests()
    check_examples()
    for diagram in ("instalacao", "producao"):
        check_map(diagram)
    print("Manifests, examples and sequence diagrams OK")
