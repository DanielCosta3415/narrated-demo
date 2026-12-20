# Inventário, tecnologias e decisões R01–R25

20/12/2026 · GitHub REST, HEAD por branch, árvore, release latest, amostras de fonte e manifestos. Cada link aponta à revisão observada. Acesso VERIFIED indica leitura de metadados. Auditoria PARTIALLY_VERIFIED indica amostragem estática, sem atestar execução, licença jurídica, maturidade ou requisitos mínimos. SO e hardware são alvos de avaliação. Testes listados por caminho não foram necessariamente executados.

Ver [edição](../integrations/EDITING.md), [modelos e pesos](../models/AI.md) e [licenças](../licensing/MATRIX.md). P0 indica fluxo existente, P1 candidato principal, P2 alternativa.

## R01 — DanielCosta3415/narrated-demo

- URL https://github.com/DanielCosta3415/narrated-demo · responsável DanielCosta3415 · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch main · [224dfc6d3d0387213ebd8b486c728681b5411dbe](https://github.com/DanielCosta3415/narrated-demo/tree/224dfc6d3d0387213ebd8b486c728681b5411dbe) · release v1.0.0
- Código MIT · pesos NOT_VERIFIED
- Finalidade, capacidade e interface — Plugin e CLI de tutoriais. Dependências — Python Node Kokoro Playwright. Alvo — Windows x64 CPU.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — plugins/narrated-demo/skills/narrated-demo/scripts/test_integration.py · sobreposição R03
- P0 · CORE_INTEGRATION — Preservar captura e pipeline v1. Revalidar ambiente ONNX.
- Evidências — [README.md](https://github.com/DanielCosta3415/narrated-demo/blob/224dfc6d3d0387213ebd8b486c728681b5411dbe/README.md) · [LICENSE](https://github.com/DanielCosta3415/narrated-demo/blob/224dfc6d3d0387213ebd8b486c728681b5411dbe/LICENSE) · [plugins/narrated-demo/app/runtime.py](https://github.com/DanielCosta3415/narrated-demo/blob/224dfc6d3d0387213ebd8b486c728681b5411dbe/plugins/narrated-demo/app/runtime.py)

## R02 — DanielCosta3415/fullstack-guardian

- URL https://github.com/DanielCosta3415/fullstack-guardian · responsável DanielCosta3415 · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch main · [d4db93d0fd7c468a9d7465a740183c452b95930c](https://github.com/DanielCosta3415/fullstack-guardian/tree/d4db93d0fd7c468a9d7465a740183c452b95930c) · release v2.3.0
- Código MIT · pesos NOT_APPLICABLE
- Finalidade, capacidade e interface — Coordenação por CLI e agentes. Dependências — Python Codex. Alvo — Windows x64 CPU.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — tests/fixtures/installer-migration/historical-e476-profiles.json · sobreposição R01
- P1 · REFERENCE_IMPLEMENTATION — Somente engenharia. Versão instalada 2.3.0, equivalência de árvore não comprovada.
- Evidências — [README.md](https://github.com/DanielCosta3415/fullstack-guardian/blob/d4db93d0fd7c468a9d7465a740183c452b95930c/README.md) · [LICENSE](https://github.com/DanielCosta3415/fullstack-guardian/blob/d4db93d0fd7c468a9d7465a740183c452b95930c/LICENSE) · [tools/guardian.py](https://github.com/DanielCosta3415/fullstack-guardian/blob/d4db93d0fd7c468a9d7465a740183c452b95930c/tools/guardian.py)

## R03 — browser-use/video-use

- URL https://github.com/browser-use/video-use · responsável browser-use · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch main · [43cfc566833548093455c9d4a46bd69913b7e552](https://github.com/browser-use/video-use/tree/43cfc566833548093455c9d4a46bd69913b7e552) · release NOT_VERIFIED
- Código MIT · pesos NOT_APPLICABLE
- Finalidade, capacidade e interface — EDL e render por scripts. Dependências — Python FFmpeg. Alvo — desktop CPU.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — tests/test_render_captions.py · sobreposição R04
- P1 · REFERENCE_IMPLEMENTATION — Referência para cortes. Isolar operações externas.
- Evidências — [README.md](https://github.com/browser-use/video-use/blob/43cfc566833548093455c9d4a46bd69913b7e552/README.md) · [LICENSE](https://github.com/browser-use/video-use/blob/43cfc566833548093455c9d4a46bd69913b7e552/LICENSE) · [pyproject.toml](https://github.com/browser-use/video-use/blob/43cfc566833548093455c9d4a46bd69913b7e552/pyproject.toml) · [helpers/render.py](https://github.com/browser-use/video-use/blob/43cfc566833548093455c9d4a46bd69913b7e552/helpers/render.py)

## R04 — SafeMantella/local-video-use

- URL https://github.com/SafeMantella/local-video-use · responsável SafeMantella · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch main · [b9d38e8a8e97b239a8274bbb589f3954f3807f2d](https://github.com/SafeMantella/local-video-use/tree/b9d38e8a8e97b239a8274bbb589f3954f3807f2d) · release NOT_VERIFIED
- Código MIT · pesos opcionais NOT_VERIFIED
- Finalidade, capacidade e interface — EDL com ASR e TTS locais. Dependências — Python FFmpeg VoiceStudio. Alvo — desktop CPU.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — NOT_VERIFIED · sobreposição R03
- P1 · REFERENCE_IMPLEMENTATION — Divergências de rotação e legendas impedem adoção direta.
- Evidências — [README.md](https://github.com/SafeMantella/local-video-use/blob/b9d38e8a8e97b239a8274bbb589f3954f3807f2d/README.md) · [LICENSE](https://github.com/SafeMantella/local-video-use/blob/b9d38e8a8e97b239a8274bbb589f3954f3807f2d/LICENSE) · [pyproject.toml](https://github.com/SafeMantella/local-video-use/blob/b9d38e8a8e97b239a8274bbb589f3954f3807f2d/pyproject.toml) · [helpers/render.py](https://github.com/SafeMantella/local-video-use/blob/b9d38e8a8e97b239a8274bbb589f3954f3807f2d/helpers/render.py)

## R05 — debpalash/VoiceStudio

- URL https://github.com/debpalash/VoiceStudio · responsável debpalash · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch main · [9a4bdeb85c02bdc60c7f1378c03da728a2177d3e](https://github.com/debpalash/VoiceStudio/tree/9a4bdeb85c02bdc60c7f1378c03da728a2177d3e) · release v0.6.1
- Código AGPL-3.0 · pesos NOT_VERIFIED
- Finalidade, capacidade e interface — Serviço HTTP de voz e transcrição. Dependências — Python PyTorch Node. Alvo — Windows GPU por motor.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — backend/tests/__init__.py · sobreposição R18
- P1 · LOCAL_SERVICE — Isolar AGPL e controlar downloads. Disco insuficiente para conjunto 1.7B.
- Evidências — [README.md](https://github.com/debpalash/VoiceStudio/blob/9a4bdeb85c02bdc60c7f1378c03da728a2177d3e/README.md) · [LICENSE](https://github.com/debpalash/VoiceStudio/blob/9a4bdeb85c02bdc60c7f1378c03da728a2177d3e/LICENSE) · [package.json](https://github.com/debpalash/VoiceStudio/blob/9a4bdeb85c02bdc60c7f1378c03da728a2177d3e/package.json) · [backend/main.py](https://github.com/debpalash/VoiceStudio/blob/9a4bdeb85c02bdc60c7f1378c03da728a2177d3e/backend/main.py)

## R06 — QwenLM/Qwen3-TTS

- URL https://github.com/QwenLM/Qwen3-TTS · responsável QwenLM · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch main · [022e286b98fbec7e1e916cb940cdf532cd9f488e](https://github.com/QwenLM/Qwen3-TTS/tree/022e286b98fbec7e1e916cb940cdf532cd9f488e) · release NOT_VERIFIED
- Código Apache-2.0 · pesos Base ver AI.md, redistribuição NOT_VERIFIED
- Finalidade, capacidade e interface — Síntese e clonagem Python Base. Dependências — PyTorch Transformers. Alvo — GPU a medir.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — examples/test_model_12hz_base.py · sobreposição R11
- P1 · OPTIONAL_PROVIDER — Comparar 0.6B e 1.7B após autorização e teste PT-BR.
- Evidências — [README.md](https://github.com/QwenLM/Qwen3-TTS/blob/022e286b98fbec7e1e916cb940cdf532cd9f488e/README.md) · [LICENSE](https://github.com/QwenLM/Qwen3-TTS/blob/022e286b98fbec7e1e916cb940cdf532cd9f488e/LICENSE) · [pyproject.toml](https://github.com/QwenLM/Qwen3-TTS/blob/022e286b98fbec7e1e916cb940cdf532cd9f488e/pyproject.toml)

## R07 — meituan-longcat/LongCat-Video

- URL https://github.com/meituan-longcat/LongCat-Video · responsável meituan-longcat · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch main · [58eb336edc5c8c63389838727e40b8c18434e54e](https://github.com/meituan-longcat/LongCat-Video/tree/58eb336edc5c8c63389838727e40b8c18434e54e) · release NOT_VERIFIED
- Código MIT · pesos Avatar 1.6 ver AI.md, auxiliares NOT_VERIFIED
- Finalidade, capacidade e interface — Avatar dirigido por áudio via script. Dependências — Torch CUDA NCCL. Alvo — Linux GPU.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — NOT_VERIFIED · sobreposição R10
- P1 · BLOCKED — VRAM e Windows sem validação. Não prometer 60 FPS nativos.
- Evidências — [README.md](https://github.com/meituan-longcat/LongCat-Video/blob/58eb336edc5c8c63389838727e40b8c18434e54e/README.md) · [LICENSE](https://github.com/meituan-longcat/LongCat-Video/blob/58eb336edc5c8c63389838727e40b8c18434e54e/LICENSE) · [requirements.txt](https://github.com/meituan-longcat/LongCat-Video/blob/58eb336edc5c8c63389838727e40b8c18434e54e/requirements.txt) · [run_streamlit.py](https://github.com/meituan-longcat/LongCat-Video/blob/58eb336edc5c8c63389838727e40b8c18434e54e/run_streamlit.py)

## R08 — michael-borck/slide-stream

- URL https://github.com/michael-borck/slide-stream · responsável michael-borck · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch main · [e3b6c3ae9044f925838a87ae16be8a4a230cc577](https://github.com/michael-borck/slide-stream/tree/e3b6c3ae9044f925838a87ae16be8a4a230cc577) · release v2.19.0
- Código MIT · pesos opcionais NOT_VERIFIED
- Finalidade, capacidade e interface — Slides narrados por CLI. Dependências — Python e ferramentas externas. Alvo — desktop.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — tests/__init__.py · sobreposição R17
- P2 · REFERENCE_IMPLEMENTATION — Adotar intercâmbio por imagens para reduzir dependências.
- Evidências — [README.md](https://github.com/michael-borck/slide-stream/blob/e3b6c3ae9044f925838a87ae16be8a4a230cc577/README.md) · [LICENSE](https://github.com/michael-borck/slide-stream/blob/e3b6c3ae9044f925838a87ae16be8a4a230cc577/LICENSE) · [pyproject.toml](https://github.com/michael-borck/slide-stream/blob/e3b6c3ae9044f925838a87ae16be8a4a230cc577/pyproject.toml) · [src/slide_stream/cli.py](https://github.com/michael-borck/slide-stream/blob/e3b6c3ae9044f925838a87ae16be8a4a230cc577/src/slide_stream/cli.py)

## R09 — Comfy-Org/ComfyUI

- URL https://github.com/comfyanonymous/ComfyUI · responsável Comfy-Org · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch master · [3c786618c44d24ee483cc5a5ca9f943e10a8ee3a](https://github.com/Comfy-Org/ComfyUI/tree/3c786618c44d24ee483cc5a5ca9f943e10a8ee3a) · release v0.49.0
- Código GPL-3.0 · pesos NOT_VERIFIED
- Finalidade, capacidade e interface — Grafo de inferência e API. Dependências — Python Torch nós externos. Alvo — Windows Linux macOS GPU variável.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — tests-unit/app_test/test_assets_default_on_processes.py · sobreposição R07
- P2 · REFERENCE_IMPLEMENTATION — Grafo dispensável para uma composição linear. Nós ampliam confiança exigida.
- Evidências — [README.md](https://github.com/Comfy-Org/ComfyUI/blob/3c786618c44d24ee483cc5a5ca9f943e10a8ee3a/README.md) · [LICENSE](https://github.com/Comfy-Org/ComfyUI/blob/3c786618c44d24ee483cc5a5ca9f943e10a8ee3a/LICENSE) · [pyproject.toml](https://github.com/Comfy-Org/ComfyUI/blob/3c786618c44d24ee483cc5a5ca9f943e10a8ee3a/pyproject.toml) · [main.py](https://github.com/Comfy-Org/ComfyUI/blob/3c786618c44d24ee483cc5a5ca9f943e10a8ee3a/main.py)

## R10 — MeiGen-AI/InfiniteTalk

- URL https://github.com/MeiGen-AI/InfiniteTalk · responsável MeiGen-AI · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch main · [50aa0a94184315407a991ae804d9b58d6d311ba8](https://github.com/MeiGen-AI/InfiniteTalk/tree/50aa0a94184315407a991ae804d9b58d6d311ba8) · release NOT_VERIFIED
- Código Apache-2.0 · pesos NOT_VERIFIED
- Finalidade, capacidade e interface — Animação por áudio e vídeo via CLI. Dependências — Torch CUDA Wan. Alvo — GPU.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — NOT_VERIFIED · sobreposição R07
- P2 · BLOCKED — 14B sem orçamento e auxiliares pendentes.
- Evidências — [README.md](https://github.com/MeiGen-AI/InfiniteTalk/blob/50aa0a94184315407a991ae804d9b58d6d311ba8/README.md) · [LICENSE.txt](https://github.com/MeiGen-AI/InfiniteTalk/blob/50aa0a94184315407a991ae804d9b58d6d311ba8/LICENSE.txt) · [requirements.txt](https://github.com/MeiGen-AI/InfiniteTalk/blob/50aa0a94184315407a991ae804d9b58d6d311ba8/requirements.txt) · [app.py](https://github.com/MeiGen-AI/InfiniteTalk/blob/50aa0a94184315407a991ae804d9b58d6d311ba8/app.py)

## R11 — OpenBMB/VoxCPM

- URL https://github.com/OpenBMB/VoxCPM · responsável OpenBMB · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch main · [300e4260b509066151d623dc9c0aa922cf82232b](https://github.com/OpenBMB/VoxCPM/tree/300e4260b509066151d623dc9c0aa922cf82232b) · release 2.0.3
- Código Apache-2.0 · pesos NOT_VERIFIED
- Finalidade, capacidade e interface — Síntese Python por referência. Dependências — Torch VoxCPM2. Alvo — GPU.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — scripts/test_pick_runtime_dtype.py · sobreposição R06
- P2 · OPTIONAL_PROVIDER — Comparador de prosódia com orçamento acima do observado.
- Evidências — [README.md](https://github.com/OpenBMB/VoxCPM/blob/300e4260b509066151d623dc9c0aa922cf82232b/README.md) · [LICENSE](https://github.com/OpenBMB/VoxCPM/blob/300e4260b509066151d623dc9c0aa922cf82232b/LICENSE) · [pyproject.toml](https://github.com/OpenBMB/VoxCPM/blob/300e4260b509066151d623dc9c0aa922cf82232b/pyproject.toml) · [app.py](https://github.com/OpenBMB/VoxCPM/blob/300e4260b509066151d623dc9c0aa922cf82232b/app.py)

## R12 — thewh1teagle/kokoro-onnx

- URL https://github.com/thewh1teagle/kokoro-onnx · responsável thewh1teagle · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch main · [41d70e032546ff4de48603a2ce2cbc95983baa76](https://github.com/thewh1teagle/kokoro-onnx/tree/41d70e032546ff4de48603a2ce2cbc95983baa76) · release model-files-v1.1
- Código MIT · pesos [Kokoro Apache-2.0](https://huggingface.co/hexgrad/Kokoro-82M), vetores separados
- Finalidade, capacidade e interface — TTS local Python. Dependências — ONNX Runtime phonemizer. Alvo — Windows CPU.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — NOT_VERIFIED · sobreposição R06
- P0 · CORE_INTEGRATION — Preservar Dora e Alex e pin da v1. Resolver falha de importação local.
- Evidências — [README.md](https://github.com/thewh1teagle/kokoro-onnx/blob/41d70e032546ff4de48603a2ce2cbc95983baa76/README.md) · [LICENSE](https://github.com/thewh1teagle/kokoro-onnx/blob/41d70e032546ff4de48603a2ce2cbc95983baa76/LICENSE) · [pyproject.toml](https://github.com/thewh1teagle/kokoro-onnx/blob/41d70e032546ff4de48603a2ce2cbc95983baa76/pyproject.toml) · [examples/app.py](https://github.com/thewh1teagle/kokoro-onnx/blob/41d70e032546ff4de48603a2ce2cbc95983baa76/examples/app.py)

## R13 — devhalf2/cutaway

- URL https://github.com/half144/cutaway · responsável devhalf2 · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch master · [89b3f855d8793695e914fa734834ea0d5b25b21d](https://github.com/devhalf2/cutaway/tree/89b3f855d8793695e914fa734834ea0d5b25b21d) · release v0.2.0
- Código MIT · pesos NOT_APPLICABLE
- Finalidade, capacidade e interface — Gravador de ações JS. Dependências — Node Chromium Playwright. Alvo — Windows CPU.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — test/capture.test.mjs · sobreposição R03
- P0 · CORE_INTEGRATION — Manter adaptação MIT interna. Redirecionamento não prova equivalência.
- Evidências — [README.md](https://github.com/devhalf2/cutaway/blob/89b3f855d8793695e914fa734834ea0d5b25b21d/README.md) · [LICENSE](https://github.com/devhalf2/cutaway/blob/89b3f855d8793695e914fa734834ea0d5b25b21d/LICENSE) · [package.json](https://github.com/devhalf2/cutaway/blob/89b3f855d8793695e914fa734834ea0d5b25b21d/package.json)

## R14 — FFmpeg/FFmpeg

- URL https://github.com/FFmpeg/FFmpeg · responsável FFmpeg · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch master · [f2651a27608601d1787168dadfcf64f841897c66](https://github.com/FFmpeg/FFmpeg/tree/f2651a27608601d1787168dadfcf64f841897c66) · release NOT_VERIFIED
- Código LGPL/GPL conforme build, v1 Gyan GPLv3 · pesos NOT_APPLICABLE
- Finalidade, capacidade e interface — Composição e sondagem CLI. Dependências — FFprobe libx264 AAC. Alvo — Windows x64 CPU.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — libavcodec/tests/.gitignore · sobreposição R15
- P0 · CORE_INTEGRATION — Build existente verificada por hash. Não embutir binários GPL.
- Evidências — [README.md](https://github.com/FFmpeg/FFmpeg/blob/f2651a27608601d1787168dadfcf64f841897c66/README.md) · [LICENSE.md](https://github.com/FFmpeg/FFmpeg/blob/f2651a27608601d1787168dadfcf64f841897c66/LICENSE.md) · [configure](https://github.com/FFmpeg/FFmpeg/blob/f2651a27608601d1787168dadfcf64f841897c66/configure) · [fftools/ffmpeg.c](https://github.com/FFmpeg/FFmpeg/blob/f2651a27608601d1787168dadfcf64f841897c66/fftools/ffmpeg.c)

## R15 — remotion-dev/remotion

- URL https://github.com/remotion-dev/remotion · responsável remotion-dev · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch main · [f7bf0e882db6f7b06e0069bb418c6792f1ec2473](https://github.com/remotion-dev/remotion/tree/f7bf0e882db6f7b06e0069bb418c6792f1ec2473) · release v4.0.550
- Código Remotion License · pesos NOT_APPLICABLE
- Finalidade, capacidade e interface — Composição React por CLI. Dependências — Node Chromium React. Alvo — desktop.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — .github/scripts/ci.test.ts · sobreposição R17
- P2 · REJECTED_WITH_REASON — Licença própria e restrições comerciais incompatíveis com adoção irrestrita.
- Evidências — [README.md](https://github.com/remotion-dev/remotion/blob/f7bf0e882db6f7b06e0069bb418c6792f1ec2473/README.md) · [LICENSE.md](https://github.com/remotion-dev/remotion/blob/f7bf0e882db6f7b06e0069bb418c6792f1ec2473/LICENSE.md) · [package.json](https://github.com/remotion-dev/remotion/blob/f7bf0e882db6f7b06e0069bb418c6792f1ec2473/package.json) · [packages/cli/src/index.ts](https://github.com/remotion-dev/remotion/blob/f7bf0e882db6f7b06e0069bb418c6792f1ec2473/packages/cli/src/index.ts)

## R16 — ManimCommunity/manim

- URL https://github.com/ManimCommunity/manim · responsável ManimCommunity · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch main · [637c86fd63af247eee6adde55fb9280a8e2ac422](https://github.com/ManimCommunity/manim/tree/637c86fd63af247eee6adde55fb9280a8e2ac422) · release v0.22.1
- Código MIT · pesos NOT_APPLICABLE
- Finalidade, capacidade e interface — Animações técnicas por CLI. Dependências — Python Cairo. Alvo — desktop CPU.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — manim/renderer/opengl/shaders/test/frag.glsl · sobreposição R17
- P2 · OPTIONAL_PROVIDER — Importar apenas mídia pré-renderizada. Não executar cenas de terceiros.
- Evidências — [README.md](https://github.com/ManimCommunity/manim/blob/637c86fd63af247eee6adde55fb9280a8e2ac422/README.md) · [LICENSE](https://github.com/ManimCommunity/manim/blob/637c86fd63af247eee6adde55fb9280a8e2ac422/LICENSE) · [pyproject.toml](https://github.com/ManimCommunity/manim/blob/637c86fd63af247eee6adde55fb9280a8e2ac422/pyproject.toml)

## R17 — heygen-com/hyperframes

- URL https://github.com/heygen-com/hyperframes · responsável heygen-com · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch main · [1bdf01f41ccef250a623749bc37160789a627c18](https://github.com/heygen-com/hyperframes/tree/1bdf01f41ccef250a623749bc37160789a627c18) · release v0.10.57
- Código Apache-2.0 · pesos NOT_APPLICABLE
- Finalidade, capacidade e interface — Motion graphics HTML e CLI. Dependências — Node navegador. Alvo — desktop CPU.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — Dockerfile.test.dockerignore · sobreposição R15
- P2 · OPTIONAL_PROVIDER — Somente exportação isolada. HTML ativo e serviços opcionais exigem controle.
- Evidências — [README.md](https://github.com/heygen-com/hyperframes/blob/1bdf01f41ccef250a623749bc37160789a627c18/README.md) · [LICENSE](https://github.com/heygen-com/hyperframes/blob/1bdf01f41ccef250a623749bc37160789a627c18/LICENSE) · [package.json](https://github.com/heygen-com/hyperframes/blob/1bdf01f41ccef250a623749bc37160789a627c18/package.json) · [packages/cli/src/api.ts](https://github.com/heygen-com/hyperframes/blob/1bdf01f41ccef250a623749bc37160789a627c18/packages/cli/src/api.ts)

## R18 — jamiepine/voicebox

- URL https://github.com/jamiepine/voicebox · responsável jamiepine · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch main · [3448b18eb769349bf64a1e54737aa368a1446678](https://github.com/jamiepine/voicebox/tree/3448b18eb769349bf64a1e54737aa368a1446678) · release v0.7.3
- Código MIT · pesos NOT_VERIFIED
- Finalidade, capacidade e interface — Perfis de voz e HTTP compatível OpenAI. Dependências — Python desktop Node. Alvo — GPU por motor.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — app/tests/captureErrors.test.ts · sobreposição R05
- P2 · REFERENCE_IMPLEMENTATION — Evitar dois gestores de modelos. Auditar origem dos pesos antes de ativar.
- Evidências — [README.md](https://github.com/jamiepine/voicebox/blob/3448b18eb769349bf64a1e54737aa368a1446678/README.md) · [LICENSE](https://github.com/jamiepine/voicebox/blob/3448b18eb769349bf64a1e54737aa368a1446678/LICENSE) · [package.json](https://github.com/jamiepine/voicebox/blob/3448b18eb769349bf64a1e54737aa368a1446678/package.json) · [backend/app.py](https://github.com/jamiepine/voicebox/blob/3448b18eb769349bf64a1e54737aa368a1446678/backend/app.py)

## R19 — antgroup/echomimic_v3

- URL https://github.com/antgroup/echomimic_v3 · responsável antgroup · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch main · [7e89489ca51c0d008fc1963ec6c03fc5bd0b9397](https://github.com/antgroup/echomimic_v3/tree/7e89489ca51c0d008fc1963ec6c03fc5bd0b9397) · release NOT_VERIFIED
- Código Apache-2.0 · pesos NOT_VERIFIED
- Finalidade, capacidade e interface — Vídeo de avatar Python. Dependências — Torch CUDA. Alvo — GPU 12 GB no caminho estudado.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — NOT_VERIFIED · sobreposição R07
- P2 · BLOCKED — Excede memória local.
- Evidências — [README.md](https://github.com/antgroup/echomimic_v3/blob/7e89489ca51c0d008fc1963ec6c03fc5bd0b9397/README.md) · [LICENSE.txt](https://github.com/antgroup/echomimic_v3/blob/7e89489ca51c0d008fc1963ec6c03fc5bd0b9397/LICENSE.txt) · [requirements.txt](https://github.com/antgroup/echomimic_v3/blob/7e89489ca51c0d008fc1963ec6c03fc5bd0b9397/requirements.txt) · [app.py](https://github.com/antgroup/echomimic_v3/blob/7e89489ca51c0d008fc1963ec6c03fc5bd0b9397/app.py)

## R20 — OpenTalker/SadTalker

- URL https://github.com/OpenTalker/SadTalker · responsável OpenTalker · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch main · [cd4c0465ae0b54a6f85af57f5c65fec9fe23e7f8](https://github.com/OpenTalker/SadTalker/tree/cd4c0465ae0b54a6f85af57f5c65fec9fe23e7f8) · release v0.0.2-rc
- Código Apache-2.0 com exceções · pesos NOT_VERIFIED
- Finalidade, capacidade e interface — Animação facial por CLI. Dependências — Torch modelos auxiliares. Alvo — Windows CPU opcional.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — src/face3d/options/test_options.py · sobreposição R07
- P2 · OPTIONAL_PROVIDER — Testar CPU somente após revisão de auxiliares e qualidade.
- Evidências — [README.md](https://github.com/OpenTalker/SadTalker/blob/cd4c0465ae0b54a6f85af57f5c65fec9fe23e7f8/README.md) · [LICENSE](https://github.com/OpenTalker/SadTalker/blob/cd4c0465ae0b54a6f85af57f5c65fec9fe23e7f8/LICENSE) · [requirements.txt](https://github.com/OpenTalker/SadTalker/blob/cd4c0465ae0b54a6f85af57f5c65fec9fe23e7f8/requirements.txt) · [inference.py](https://github.com/OpenTalker/SadTalker/blob/cd4c0465ae0b54a6f85af57f5c65fec9fe23e7f8/inference.py)

## R21 — resemble-ai/chatterbox

- URL https://github.com/resemble-ai/chatterbox · responsável resemble-ai · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch master · [ab55923c27757c90cfcc407baa57dc25a7d25217](https://github.com/resemble-ai/chatterbox/tree/ab55923c27757c90cfcc407baa57dc25a7d25217) · release v0.1.2
- Código MIT · pesos NOT_VERIFIED
- Finalidade, capacidade e interface — Voz multilíngue Python. Dependências — Torch modelos de voz. Alvo — GPU por validar.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — NOT_VERIFIED · sobreposição R06
- P2 · REFERENCE_IMPLEMENTATION — Comparador PT-BR com manutenção incerta.
- Evidências — [README.md](https://github.com/resemble-ai/chatterbox/blob/ab55923c27757c90cfcc407baa57dc25a7d25217/README.md) · [LICENSE](https://github.com/resemble-ai/chatterbox/blob/ab55923c27757c90cfcc407baa57dc25a7d25217/LICENSE) · [pyproject.toml](https://github.com/resemble-ai/chatterbox/blob/ab55923c27757c90cfcc407baa57dc25a7d25217/pyproject.toml)

## R22 — brentlaster/ai-avatar-studio

- URL https://github.com/brentlaster/ai-avatar-studio · responsável brentlaster · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch main · [ca324abd3b4175773bc529c8e1605abdc350ebc5](https://github.com/brentlaster/ai-avatar-studio/tree/ca324abd3b4175773bc529c8e1605abdc350ebc5) · release NOT_VERIFIED
- Código GPL-3.0 · pesos NOT_VERIFIED
- Finalidade, capacidade e interface — Apresentação em Gradio. Dependências — requests FFmpeg APIs. Alvo — desktop com serviços.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — SadTalker/src/face3d/options/test_options.py · sobreposição R08
- P2 · REJECTED_WITH_REASON — Fluxo v2 por APIs incompatível com privacidade local padrão.
- Evidências — [README.md](https://github.com/brentlaster/ai-avatar-studio/blob/ca324abd3b4175773bc529c8e1605abdc350ebc5/README.md) · [LICENSE](https://github.com/brentlaster/ai-avatar-studio/blob/ca324abd3b4175773bc529c8e1605abdc350ebc5/LICENSE) · [requirements.txt](https://github.com/brentlaster/ai-avatar-studio/blob/ca324abd3b4175773bc529c8e1605abdc350ebc5/requirements.txt) · [app.py](https://github.com/brentlaster/ai-avatar-studio/blob/ca324abd3b4175773bc529c8e1605abdc350ebc5/app.py)

## R23 — PunithVT/ai-avatar-system

- URL https://github.com/PunithVT/ai-avatar-system · responsável PunithVT · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch main · [b1d2ac22d4370a19077d65fa3136555d114c18eb](https://github.com/PunithVT/ai-avatar-system/tree/b1d2ac22d4370a19077d65fa3136555d114c18eb) · release NOT_VERIFIED
- Código MIT · pesos NOT_VERIFIED
- Finalidade, capacidade e interface — Conversa FastAPI e sincronização. Dependências — Whisper Chatterbox MuseTalk Ollama. Alvo — CUDA.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — backend/tests/__init__.py · sobreposição R07
- P2 · REFERENCE_IMPLEMENTATION — Útil como referência temporal. Conversa fora do escopo inicial.
- Evidências — [README.md](https://github.com/PunithVT/ai-avatar-system/blob/b1d2ac22d4370a19077d65fa3136555d114c18eb/README.md) · [LICENSE](https://github.com/PunithVT/ai-avatar-system/blob/b1d2ac22d4370a19077d65fa3136555d114c18eb/LICENSE) · [backend/main.py](https://github.com/PunithVT/ai-avatar-system/blob/b1d2ac22d4370a19077d65fa3136555d114c18eb/backend/main.py)

## R24 — duixcom/Duix-Avatar

- URL https://github.com/duixcom/Duix-Avatar · responsável duixcom · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch main · [1328feb5871448c8fa3d0e45b3bbc87e7c1d458a](https://github.com/duixcom/Duix-Avatar/tree/1328feb5871448c8fa3d0e45b3bbc87e7c1d458a) · release v1.0.6
- Código DUIX Community · pesos NOT_VERIFIED
- Finalidade, capacidade e interface — Avatar Electron e API. Dependências — Node Docker. Alvo — Windows Ubuntu.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — NOT_VERIFIED · sobreposição R07
- P2 · REJECTED_WITH_REASON — Licença comunitária exige análise comercial acima de mil usuários mensais nos cenários previstos.
- Evidências — [README.md](https://github.com/duixcom/Duix-Avatar/blob/1328feb5871448c8fa3d0e45b3bbc87e7c1d458a/README.md) · [LICENSE](https://github.com/duixcom/Duix-Avatar/blob/1328feb5871448c8fa3d0e45b3bbc87e7c1d458a/LICENSE) · [package.json](https://github.com/duixcom/Duix-Avatar/blob/1328feb5871448c8fa3d0e45b3bbc87e7c1d458a/package.json) · [src/main/index.js](https://github.com/duixcom/Duix-Avatar/blob/1328feb5871448c8fa3d0e45b3bbc87e7c1d458a/src/main/index.js)

## R25 — ollama/ollama

- URL https://github.com/ollama/ollama · responsável ollama · acesso VERIFIED · análise PARTIALLY_VERIFIED
- Branch main · [8a71c43b48a2f3adc89651b62d0ee95060f08cea](https://github.com/ollama/ollama/tree/8a71c43b48a2f3adc89651b62d0ee95060f08cea) · release v0.40.25
- Código MIT · pesos NOT_VERIFIED
- Finalidade, capacidade e interface — Servidor e CLI de LLM. Dependências — Go modelos externos. Alvo — desktop CPU ou GPU.
- Maturidade operacional NOT_VERIFIED · testes por amostragem — app/store/test_home_test.go · sobreposição R02
- P2 · REJECTED_WITH_REASON — Roteirização já coberta por Codex. Segundo LLM sem requisito independente.
- Evidências — [README.md](https://github.com/ollama/ollama/blob/8a71c43b48a2f3adc89651b62d0ee95060f08cea/README.md) · [LICENSE](https://github.com/ollama/ollama/blob/8a71c43b48a2f3adc89651b62d0ee95060f08cea/LICENSE) · [go.mod](https://github.com/ollama/ollama/blob/8a71c43b48a2f3adc89651b62d0ee95060f08cea/go.mod) · [main.go](https://github.com/ollama/ollama/blob/8a71c43b48a2f3adc89651b62d0ee95060f08cea/main.go)
