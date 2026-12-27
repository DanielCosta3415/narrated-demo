"""Offline checks for repository documentation and the packaged skill."""
import ast
import html
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/narrated-demo"
SKILL = PLUGIN / "skills/narrated-demo"
ATLAS = ROOT / "docs/atlas"
REQUIRED = {"instalacao", "producao", "studio", "voz", "consentimento",
            "facial", "gpu", "qualidade", "desktop", "audio", "foto", "projeto", "capitulos", "percepcao"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def check_links():
    if (ROOT / ".git").exists():
        if __package__:
            from .inventory import files
        else:
            from inventory import files
        pages = [ROOT / name for name in files(ROOT) if name.lower().endswith(".md")]
    else:
        pages = list(ROOT.rglob("*.[mM][dD]"))
    count = 0
    for page in pages:
        for match in re.finditer(r"\]\((<[^>]+>|[^\s)]+)", page.read_text(encoding="utf-8")):
            url = urlsplit(match[1].strip("<>"))
            if url.scheme or url.netloc or not (url.path or url.fragment):
                continue
            target = (page.parent / unquote(url.path)).resolve() if url.path else page
            require(target.is_relative_to(ROOT) and target.exists(),
                    f"{page.relative_to(ROOT)}: broken local link {match[1]}")
            if url.fragment and target.suffix.lower() == ".md":
                headings = re.findall(r"(?m)^#{1,6} +(.+)$", target.read_text(encoding="utf-8"))
                anchors = {re.sub(r"[^\w -]", "", h.lower()).strip().replace(" ", "-")
                           for h in headings}
                require(unquote(url.fragment) in anchors,
                        f"{page.relative_to(ROOT)}: unknown heading {match[1]}")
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


def check_map(name, folder=ATLAS):
    path = folder / f"{name}.json"
    data = read(path)
    page = html.unescape(path.with_suffix(".html").read_text(encoding="utf-8"))
    require(data["schema_version"] == 1 and data["diagram_type"] == "sequence" and
            data["meta"]["output"] == f"{name}.html" and data["meta"]["title"] in page,
            f"{name}: inconsistent diagram metadata")
    ids = {p["id"] for p in data["participants"]}
    nodes = re.findall(r'data-node-id="([^"]+)" data-node-label="([^"]+)" [^>]*?data-node-kind="([^"]+)"', page)
    require(nodes == [(p["id"], p["label"], p["type"]) for p in data["participants"]],
            f"{name}: inconsistent participants")
    require(len(ids) == len(data["participants"]) and data["messages"],
            f"{name}: duplicate participants or no messages")
    expected = []
    for m in data["messages"]:
        require({m["from"], m["to"]} <= ids, f"{name}: unknown participant in {m['id']}")
        expected.append((m["from"], m["to"], m["label"], m["id"]))
    rendered = re.findall(r'data-edge-from="([^"]+)" data-edge-to="([^"]+)" '
                          r'data-edge-label="([^"]+)" [^>]*?data-edge-id="([^"]+)"', page)
    require(rendered == expected, f"{name}: regenerate HTML from JSON")
    positions = re.findall(r'data-composition-edge-id="([^"]+)" data-composition-points="[^,"]+,([0-9.]+);', page)
    require([(key, float(y)) for key, y in positions] ==
            [(m["id"], m["y"]) for m in data["messages"]],
            f"{name}: regenerate HTML after moving messages")
    require(len({m["id"] for m in data["messages"]}) == len(expected),
            f"{name}: duplicate message ID")


def check_atlas(folder=ATLAS):
    sources = {p.stem for p in folder.glob("*.json")}
    outputs = {p.stem for p in folder.glob("*.html")}
    require(REQUIRED <= sources and sources == outputs, "Missing or orphaned diagram")
    guide = (folder.parent / "ARQUITETURA.md").read_text(encoding="utf-8")
    for name in sorted(sources):
        check_map(name, folder)
        for ext in ("json", "html"):
            require(f"](atlas/{name}.{ext})" in guide, f"Unlisted diagram {name}.{ext}")
    print(f"{len(sources)} Archify pairs OK")


def check_versions():
    brand = "Narrated Demo Studio — AI Video Production, Voice & Virtual Presenters"
    for name in ("README.md", "CHANGELOG.md", "desktop/narrated-demo/SKILL.md"):
        require(brand in (ROOT / name).read_text(encoding="utf-8"), f"{name}: check Studio name")
    tree = ast.parse((ROOT / "studio/neural.py").read_bytes())
    versions = [node.value.value for node in ast.walk(tree) if isinstance(node, ast.keyword)
                and node.arg == "version" and isinstance(node.value, ast.Constant)]
    require(len(versions) == 1, "Unknown motion version in studio/neural.py")
    motion = f"v{versions[0]}"
    plugin = read(PLUGIN / "plugin.json")["version"]
    for diagram in ("instalacao", "producao"):
        title = read(ATLAS / f"{diagram}.json")["meta"]["title"]
        require(title.startswith(f"Plugin {plugin} · "), f"{diagram}: check plugin version")
    for name, prefix in (("desktop/narrated-demo/SKILL.md", "Versão "), ("CHANGELOG.md", "## ")):
        lines = (ROOT / name).read_text(encoding="utf-8").splitlines()
        first = next((line for line in lines if line.startswith(prefix)), "")
        require(first.split()[1:2] == [plugin + ("." if prefix == "Versão " else "")], f"{name}: check release")
    for path in ("README.md", "CHANGELOG.md"):
        body = (ROOT / path).read_text(encoding="utf-8")
        require(re.search(rf"(?<![\w.]){re.escape(plugin)}(?!\w|\.\d)", body) and f"](docs/MOVIMENTO-{motion.upper()}.md)" in body,
                f"{path}: check plugin and motion versions")
    for name in ("gpu", "facial"):
        labels = [m["label"] for m in read(ATLAS / f"{name}.json")["messages"]]
        require(any(re.search(rf"\b{re.escape(motion)}\b(?!\.\d)", label) for label in labels),
                f"{name}: check motion version")


if __name__ == "__main__":
    check_links()
    check_manifests()
    check_examples()
    check_atlas()
    check_versions()
    print("Manifests, examples and sequence diagrams OK")
