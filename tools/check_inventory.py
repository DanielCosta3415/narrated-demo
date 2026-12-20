"""Offline structural check. It does not attest upstream content."""
import re
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"
URLS = ["DanielCosta3415/narrated-demo","DanielCosta3415/fullstack-guardian","browser-use/video-use","SafeMantella/local-video-use","debpalash/VoiceStudio","QwenLM/Qwen3-TTS","meituan-longcat/LongCat-Video","michael-borck/slide-stream","comfyanonymous/ComfyUI","MeiGen-AI/InfiniteTalk","OpenBMB/VoxCPM","thewh1teagle/kokoro-onnx","half144/cutaway","FFmpeg/FFmpeg","remotion-dev/remotion","ManimCommunity/manim","heygen-com/hyperframes","jamiepine/voicebox","antgroup/echomimic_v3","OpenTalker/SadTalker","resemble-ai/chatterbox","brentlaster/ai-avatar-studio","PunithVT/ai-avatar-system","duixcom/Duix-Avatar","ollama/ollama"]

def check(text, matrix):
    entries = re.split(r"^## ", text, flags=re.M)[1:]
    if len(entries) != len(URLS):
        raise ValueError("Expected 25 records")
    for n, (entry, name) in enumerate(zip(entries, URLS), 1):
        key = f"R{n:02}"
        decision = re.search(r"· (CORE_INTEGRATION|LOCAL_SERVICE|OPTIONAL_PROVIDER|REFERENCE_IMPLEMENTATION|TRANSITIVE_DEPENDENCY|REJECTED_WITH_REASON|BLOCKED|UNAVAILABLE) — .{10,}", entry)
        if not entry.startswith(key+" — ") or not decision:
            raise ValueError(key)
        if not all(x in entry for x in ["https://github.com/"+name+" ·", "acesso VERIFIED", "Código ", "pesos ", "Dependências — ", "Evidências — ", "/blob/"]):
            raise ValueError(key+" missing evidence")
        if not re.search(r"/tree/[0-9a-f]{40}\)", entry):
            raise ValueError(key+" missing commit")
        rows = [x for x in matrix.splitlines() if x.startswith(key+" | ")]
        if len(rows)!=1 or not rows[0].endswith(" | "+decision[1]) or "/blob/" not in rows[0]:
            raise ValueError(key+" license matrix")
    for package in ("onnxruntime", "kokoro-onnx", "playwright-core"):
        if package not in matrix:
            raise ValueError(package)

if __name__ == "__main__":
    check((DOCS/"research/REPOSITORY-INVENTORY.md").read_text(encoding="utf8"),
          (DOCS/"licensing/MATRIX.md").read_text(encoding="utf8"))
    print("25 unique ordered IDs, decisions, revisions and license references")
