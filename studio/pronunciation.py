"""Read-only PT-BR pronunciation suggestions. No inference or project edits."""
import argparse
import json
import os
from pathlib import Path
import re
import unicodedata

from . import consent


# Scan whole terms so "3" cannot expand inside 3,14 or 3.000. Keep the final
# period separate until we know whether it belongs to an abbreviation.
TERM = re.compile(r"\w+(?:[.-]\w+|(?<=\d),\d+)*")


def _text(value, limit):
    return (type(value) is str and 1 <= len(value) <= limit and value.strip()
            and value.isprintable() and not set(value).intersection("<>\\/")
            and unicodedata.is_normalized("NFC", value))


def _validate_lexicon(lexicon):
    if type(lexicon) is not dict or not 1 <= len(lexicon) <= 128:
        raise ValueError("Provide 1–128 literal pronunciations")
    for key, spoken in lexicon.items():
        if (not _text(key, 40) or not TERM.fullmatch(key.removesuffix("."))
                or not _text(spoken, 120) or spoken.strip() != spoken):
            raise ValueError("Invalid term or pronunciation")
        if key.endswith(".") and key[:-1] in lexicon:
            raise ValueError("Conflicting dotted and plain terms")


def _suggest(text, lexicon, limit):
    if not _text(text, limit):
        raise ValueError("Invalid or unsupported narration")
    parts = []
    cursor = count = 0
    for match in TERM.finditer(text):
        term, end = match.group(), match.end()
        if text.startswith(".", end) and term + "." in lexicon:
            term += "."
            # Keep a sentence-ending period, including before closing quotes.
            if text[end+1:].strip(' ”’")»'):
                end += 1
        if term in lexicon:
            parts.extend((text[cursor:match.start()], lexicon[term]))
            count += 1
            cursor = end
    parts.append(text[cursor:])
    suggestion = "".join(parts)
    if not _text(suggestion, limit):
        raise ValueError("Suggestion exceeds the voice limit")
    return suggestion, count


def preview(project, lexicon):
    """Inspect narration only. Media paths, grants and profiles are never opened."""
    _validate_lexicon(lexicon)
    if (type(project) is not dict or type(project.get("schema_version")) is not int
            or project["schema_version"] != 3 or project.get("voice") not in ("Dora", "Alex", "QwenClone")
            or type(project.get("scenes")) is not list or not 1 <= len(project["scenes"]) <= 24):
        raise ValueError("Unsupported project")
    limit = 160 if project["voice"] == "QwenClone" else 240
    scenes = []
    seen = set()
    for scene in project["scenes"]:
        if (type(scene) is not dict or type(scene.get("id")) is not str
                or not re.fullmatch("[a-z][a-z0-9_-]{0,39}", scene["id"]) or scene["id"] in seen):
            raise ValueError("Invalid or duplicate scene ID")
        seen.add(scene["id"])
        suggestion, count = _suggest(scene.get("text"), lexicon, limit)
        scenes.append(dict(id=scene["id"], suggestion=suggestion, replacements=count))
    return dict(schema_version=1, review_required=True, scenes=scenes)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("project", type=Path)
    parser.add_argument("--lexicon", type=Path, required=True,
                        help='UTF-8 JSON mapping exact terms to spoken forms, e.g. {"API":"a pê i"}')
    args = parser.parse_args()
    try:
        inputs = [consent._json(consent._read(Path(os.path.abspath(path)), 65536))
                  for path in (args.project, args.lexicon)]
        report = preview(*inputs)
    except (OSError, ValueError, RecursionError):
        parser.exit(1, "Check local JSON, unique terms, narration and voice limits\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
