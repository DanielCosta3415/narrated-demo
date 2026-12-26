"""Exercise actual capture and both local voices using only a fictional fixture."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

def closing_for(voice):
    thanks = {"Dora": "Obrigada", "Alex": "Obrigado"}[voice]
    return f"O pedido foi salvo. {thanks} por acompanhar."

def fixture_plan(page):
    return {"url": page.as_uri(),
            "viewport": {"width": 1440, "height": 810}, "captureScale": 1,
            "steps": [
                {"action": "click", "selector": "#save", "validationAudit": True,
                 "expectValidation": {"field": "#description", "empty": "#result", "label": "Descrição"}},
                {"action": "type", "selector": "#description", "text": "Pedido fictício"},
                {"action": "click", "selector": "#save",
                 "expect": '#result:text-is("Pedido fictício salvo: Pedido fictício")'}]}

def reserve_output(output):
    try:
        output.mkdir(parents=True, exist_ok=False)
    except FileExistsError as error:
        raise FileExistsError("Escolha uma pasta nova para cada autoteste.") from error

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("runtime")
    parser.add_argument("output")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    skill = root / "skills/narrated-demo"
    runtime = json.loads(Path(args.runtime).read_text(encoding="utf-8-sig"))
    output = Path(args.output).resolve()
    reserve_output(output)
    def write(name, content):
        path = output / name
        path.write_text(json.dumps(content, ensure_ascii=False), encoding="utf-8")
        return path
    plan = write("plan.json", fixture_plan(skill / "assets/fixture.html"))
    env = dict(os.environ, PLAYWRIGHT_BROWSERS_PATH=runtime["browsers"])
    subprocess.run([runtime["node"], str(skill / "scripts/capture.mjs"), str(plan),
                    str(output / "recording"), runtime["node_deps"], "pt-BR"], env=env, check=True)
    recording = output / "recording/timeline.json"
    capture = json.loads(recording.read_text(encoding="utf-8"))
    if (capture.get("status") != "complete" or len(capture.get("steps", [])) != 3 or
            capture["steps"][0].get("validation") != {"label": "Descrição", "resultEmpty": True}):
        raise ValueError("A captura não comprovou a validação inicial da descrição.")
    sys.path.insert(0, str(root / "app"))
    from configure import resolve
    for voice in ("Dora", "Alex"):
        before = f"Olá, o meu nome é {voice} e neste vídeo irei demonstrar um pedido fictício."
        closing = closing_for(voice)
        units = write(f"units-{voice}.json", {"schema_version": 1, "units": [{
            "id": "save-order", "chapter": "Exemplo", "title": "Pedido fictício", "steps": [0, 1, 2],
            "before": {"text_display": before, "text_tts": before},
            "during": {"text_display": "Preencho a descrição.", "text_tts": "Preencho a descrição."},
            "after": {"text_display": closing, "text_tts": closing},
            "grounding": [{"claim": "Pedido fictício salvo", "status": "confirmed", "evidence": "Expectativa de captura e fixture local"}]}]})
        config = resolve(runtime, recording, units, output / voice, voice)
        cfg = write(f"config-{voice}.json", config)
        subprocess.run([runtime["python"], str(skill / "scripts/test_integration.py"), str(cfg)], check=True)
    print("Captura e validação técnica com Dora e Alex concluídas; revisão humana permanece separada.")

if __name__ == "__main__":
    main()
