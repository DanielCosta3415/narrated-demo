"""Check the offline research ledger against its fixed evidence links."""
from pathlib import Path
import re

FILE = Path(__file__).resolve().parents[1]/"docs/research/REPOSITORY-INVENTORY.md"


def check(text):
    entries = re.split(r"(?m)^## ", text)[1:]
    if len(entries) != 25:
        raise ValueError("Expected 25 entries")
    for index, entry in enumerate(entries, 1):
        key = f"R{index:02}"
        header = re.match(r"(R\d\d) · \[([^]]+)\]\(https://github.com/([^/]+/[^/]+)/tree/([a-f0-9]{40})\)", entry)
        if not header or header[1] != key or header[2] != header[3]:
            raise ValueError(key + " missing immutable revision")
        prefix = "https://github.com/" + header[2] + "/blob/" + header[4] + "/"
        links = re.findall(r"\]\((https://github.com/[^)]+/blob/[^)]+)\)", entry)
        if not links or any(not url.startswith(prefix) for url in links) or not any(
                url.startswith(prefix+"LICENSE") for url in links):
            raise ValueError(key + " invalid license evidence")
        for marker in ("PARTIALLY_VERIFIED", "Código ", "Pesos ", "Dependências principais",
                       "Ambiente de interesse", "caminhos de teste"):
            if marker not in entry:
                raise ValueError(key + " missing " + marker)
        if not re.search(r"(?m)^(CORE_INTEGRATION|OPTIONAL_PROVIDER|REFERENCE_IMPLEMENTATION|BLOCKED|REJECTED_WITH_REASON) · Prioridade [123]\. .{12,}", entry):
            raise ValueError(key + " missing decision or rationale")


if __name__ == "__main__":
    check(FILE.read_text(encoding="utf8"))
    print("R01-R25 structure and references OK")
