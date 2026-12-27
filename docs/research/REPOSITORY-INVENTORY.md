# Inventário e matriz de licenças · 26/12/2026

O [Narrated Demo Studio — AI Video Production, Voice & Virtual Presenters](../STUDIO.md) dispõe de um [guia para preparar referências autorizadas](../REFERENCIAS.md). Este inventário preserva as 25 revisões da triagem M1. Leia as decisões junto aos estudos de [núcleo](CORE.md), [edição](EDITING.md), [voz](VOICE.md) e [avatar](AVATAR.md). Para identificar os componentes efetivamente usados no Studio depois da triagem, consulte os [avisos de terceiros](../../THIRD_PARTY.md) e a [arquitetura do Studio](../architecture/STUDIO.md). A classificação de um candidato como opcional não implica instalação ou aprovação dos pesos.

Acesso público verificado por API GitHub, árvore e amostra de blobs em cada revisão. PARTIALLY_VERIFIED limita a análise a essa amostra. Links fixam autoria organizacional, nome e versão. Tags indicam a última release retornada, não a revisão executada. Maturidade aproximada pela presença de release e testes por nome de caminho. Só a base local e seu runtime foram exercitados nesta coleta. Compatibilidade externa, ambientes sem SO indicado, pesos sem licença explícita e execução de testes upstream permanecem NOT_VERIFIED. Prioridade 1 para o núcleo, 2 para ensaios e 3 para referências ou exclusões. Travessão indica pesos não aplicáveis.

## R01 · [DanielCosta3415/narrated-demo](https://github.com/DanielCosta3415/narrated-demo/tree/f1ecb02f52bc870ce1ee4dac21c46ad728a19c64)

PARTIALLY_VERIFIED · main · v2.0.0 · 9 caminhos de teste

Código MIT · Pesos Kokoro separado

Produção local de tutoriais via CLI e skill. Dependências principais incluem Python, Node, Playwright, FFmpeg, Kokoro. Ambiente de interesse Windows CPU.

CORE_INTEGRATION · Prioridade 1. Preservar v2 e isolar evolução para evitar quebra de entregas.

[LICENSE](https://github.com/DanielCosta3415/narrated-demo/blob/f1ecb02f52bc870ce1ee4dac21c46ad728a19c64/LICENSE) · [README.md](https://github.com/DanielCosta3415/narrated-demo/blob/f1ecb02f52bc870ce1ee4dac21c46ad728a19c64/README.md) · [plugins/narrated-demo/dependencies/package.json](https://github.com/DanielCosta3415/narrated-demo/blob/f1ecb02f52bc870ce1ee4dac21c46ad728a19c64/plugins/narrated-demo/dependencies/package.json) · [plugins/narrated-demo/skills/narrated-demo/assets/requirements.txt](https://github.com/DanielCosta3415/narrated-demo/blob/f1ecb02f52bc870ce1ee4dac21c46ad728a19c64/plugins/narrated-demo/skills/narrated-demo/assets/requirements.txt) · [plugins/narrated-demo/skills/narrated-demo/scripts/pipeline.py](https://github.com/DanielCosta3415/narrated-demo/blob/f1ecb02f52bc870ce1ee4dac21c46ad728a19c64/plugins/narrated-demo/skills/narrated-demo/scripts/pipeline.py) · [plugins/narrated-demo/skills/narrated-demo/scripts/test_pipeline.py](https://github.com/DanielCosta3415/narrated-demo/blob/f1ecb02f52bc870ce1ee4dac21c46ad728a19c64/plugins/narrated-demo/skills/narrated-demo/scripts/test_pipeline.py) · [plugins/narrated-demo/skills/narrated-demo/scripts/cutaway/plan.mjs](https://github.com/DanielCosta3415/narrated-demo/blob/f1ecb02f52bc870ce1ee4dac21c46ad728a19c64/plugins/narrated-demo/skills/narrated-demo/scripts/cutaway/plan.mjs) · [plugins/narrated-demo/skills/narrated-demo/scripts/cutaway/record.mjs](https://github.com/DanielCosta3415/narrated-demo/blob/f1ecb02f52bc870ce1ee4dac21c46ad728a19c64/plugins/narrated-demo/skills/narrated-demo/scripts/cutaway/record.mjs) · [plugins/narrated-demo/skills/narrated-demo/scripts/cutaway/render.mjs](https://github.com/DanielCosta3415/narrated-demo/blob/f1ecb02f52bc870ce1ee4dac21c46ad728a19c64/plugins/narrated-demo/skills/narrated-demo/scripts/cutaway/render.mjs) · [plugins/narrated-demo/skills/narrated-demo/scripts/cutaway/render/scene.mjs](https://github.com/DanielCosta3415/narrated-demo/blob/f1ecb02f52bc870ce1ee4dac21c46ad728a19c64/plugins/narrated-demo/skills/narrated-demo/scripts/cutaway/render/scene.mjs) · [tests/self_test.py](https://github.com/DanielCosta3415/narrated-demo/blob/f1ecb02f52bc870ce1ee4dac21c46ad728a19c64/tests/self_test.py) · [tests/test_media.py](https://github.com/DanielCosta3415/narrated-demo/blob/f1ecb02f52bc870ce1ee4dac21c46ad728a19c64/tests/test_media.py)

## R02 · [DanielCosta3415/fullstack-guardian](https://github.com/DanielCosta3415/fullstack-guardian/tree/fcf0864e2b845192d98389500db376e67b60cf5e)

PARTIALLY_VERIFIED · main · v2.4.4 · 69 caminhos de teste

Código MIT · Pesos —

Coordenação e auditoria via CLI. Dependências principais incluem Python, Codex. Ambiente de interesse Windows CPU.

CORE_INTEGRATION · Prioridade 1. Reusar a instalação fora do produto e evitar empacotar privilégios.

[LICENSE](https://github.com/DanielCosta3415/fullstack-guardian/blob/fcf0864e2b845192d98389500db376e67b60cf5e/LICENSE) · [README.md](https://github.com/DanielCosta3415/fullstack-guardian/blob/fcf0864e2b845192d98389500db376e67b60cf5e/README.md) · [tools/guardian.py](https://github.com/DanielCosta3415/fullstack-guardian/blob/fcf0864e2b845192d98389500db376e67b60cf5e/tools/guardian.py) · [tests/test_guardian.py](https://github.com/DanielCosta3415/fullstack-guardian/blob/fcf0864e2b845192d98389500db376e67b60cf5e/tests/test_guardian.py) · [tools/guardian_audit.py](https://github.com/DanielCosta3415/fullstack-guardian/blob/fcf0864e2b845192d98389500db376e67b60cf5e/tools/guardian_audit.py) · [tools/guardian_hooks.py](https://github.com/DanielCosta3415/fullstack-guardian/blob/fcf0864e2b845192d98389500db376e67b60cf5e/tools/guardian_hooks.py) · [tools/guardian_packs.py](https://github.com/DanielCosta3415/fullstack-guardian/blob/fcf0864e2b845192d98389500db376e67b60cf5e/tools/guardian_packs.py) · [tools/guardian_trace.py](https://github.com/DanielCosta3415/fullstack-guardian/blob/fcf0864e2b845192d98389500db376e67b60cf5e/tools/guardian_trace.py) · [install.py](https://github.com/DanielCosta3415/fullstack-guardian/blob/fcf0864e2b845192d98389500db376e67b60cf5e/install.py)

## R03 · [browser-use/video-use](https://github.com/browser-use/video-use/tree/43cfc566833548093455c9d4a46bd69913b7e552)

PARTIALLY_VERIFIED · main · release NOT_VERIFIED · 3 caminhos de teste

Código MIT · Pesos ASR a conferir

Montagem por transcrição via helpers. Dependências principais incluem Python, FFmpeg, ASR. Ambiente de interesse CPU ou GPU.

REFERENCE_IMPLEMENTATION · Prioridade 3. Inspirar EDL sem comandos arbitrários ou serviços externos.

[LICENSE](https://github.com/browser-use/video-use/blob/43cfc566833548093455c9d4a46bd69913b7e552/LICENSE) · [README.md](https://github.com/browser-use/video-use/blob/43cfc566833548093455c9d4a46bd69913b7e552/README.md) · [pyproject.toml](https://github.com/browser-use/video-use/blob/43cfc566833548093455c9d4a46bd69913b7e552/pyproject.toml) · [helpers/render.py](https://github.com/browser-use/video-use/blob/43cfc566833548093455c9d4a46bd69913b7e552/helpers/render.py) · [helpers/transcribe.py](https://github.com/browser-use/video-use/blob/43cfc566833548093455c9d4a46bd69913b7e552/helpers/transcribe.py) · [helpers/timeline_view.py](https://github.com/browser-use/video-use/blob/43cfc566833548093455c9d4a46bd69913b7e552/helpers/timeline_view.py) · [tests/test_render_fps.py](https://github.com/browser-use/video-use/blob/43cfc566833548093455c9d4a46bd69913b7e552/tests/test_render_fps.py) · [helpers/pack_transcripts.py](https://github.com/browser-use/video-use/blob/43cfc566833548093455c9d4a46bd69913b7e552/helpers/pack_transcripts.py) · [helpers/transcribe_batch.py](https://github.com/browser-use/video-use/blob/43cfc566833548093455c9d4a46bd69913b7e552/helpers/transcribe_batch.py) · [helpers/grade.py](https://github.com/browser-use/video-use/blob/43cfc566833548093455c9d4a46bd69913b7e552/helpers/grade.py)

## R04 · [SafeMantella/local-video-use](https://github.com/SafeMantella/local-video-use/tree/b9d38e8a8e97b239a8274bbb589f3954f3807f2d)

PARTIALLY_VERIFIED · main · release NOT_VERIFIED · 0 caminhos de teste

Código MIT · Pesos ASR e voz a conferir

Montagem local com voz via helpers. Dependências principais incluem Python, FFmpeg, VoiceStudio. Ambiente de interesse GPU opcional.

REFERENCE_IMPLEMENTATION · Prioridade 3. Separar tempos estimados de tempos medidos e evitar dependência do servidor.

[LICENSE](https://github.com/SafeMantella/local-video-use/blob/b9d38e8a8e97b239a8274bbb589f3954f3807f2d/LICENSE) · [README.md](https://github.com/SafeMantella/local-video-use/blob/b9d38e8a8e97b239a8274bbb589f3954f3807f2d/README.md) · [pyproject.toml](https://github.com/SafeMantella/local-video-use/blob/b9d38e8a8e97b239a8274bbb589f3954f3807f2d/pyproject.toml) · [helpers/render.py](https://github.com/SafeMantella/local-video-use/blob/b9d38e8a8e97b239a8274bbb589f3954f3807f2d/helpers/render.py) · [helpers/transcribe.py](https://github.com/SafeMantella/local-video-use/blob/b9d38e8a8e97b239a8274bbb589f3954f3807f2d/helpers/transcribe.py) · [helpers/timeline_view.py](https://github.com/SafeMantella/local-video-use/blob/b9d38e8a8e97b239a8274bbb589f3954f3807f2d/helpers/timeline_view.py) · [helpers/voicestudio_tts.py](https://github.com/SafeMantella/local-video-use/blob/b9d38e8a8e97b239a8274bbb589f3954f3807f2d/helpers/voicestudio_tts.py) · [helpers/pack_transcripts.py](https://github.com/SafeMantella/local-video-use/blob/b9d38e8a8e97b239a8274bbb589f3954f3807f2d/helpers/pack_transcripts.py) · [helpers/transcribe_batch.py](https://github.com/SafeMantella/local-video-use/blob/b9d38e8a8e97b239a8274bbb589f3954f3807f2d/helpers/transcribe_batch.py) · [helpers/grade.py](https://github.com/SafeMantella/local-video-use/blob/b9d38e8a8e97b239a8274bbb589f3954f3807f2d/helpers/grade.py)

## R05 · [debpalash/VoiceStudio](https://github.com/debpalash/VoiceStudio/tree/089f6ffa50c12139595b1753a598a9121f1053f2)

PARTIALLY_VERIFIED · main · v0.6.3 · 2382 caminhos de teste

Código AGPL-3.0 · Pesos por motor

Estúdio de síntese via API. Dependências principais incluem Python, Torch, Node. Ambiente de interesse CUDA.

REFERENCE_IMPLEMENTATION · Prioridade 3. Evitar duplicação de UI e acoplamento AGPL.

[LICENSE](https://github.com/debpalash/VoiceStudio/blob/089f6ffa50c12139595b1753a598a9121f1053f2/LICENSE) · [README.md](https://github.com/debpalash/VoiceStudio/blob/089f6ffa50c12139595b1753a598a9121f1053f2/README.md) · [LICENSE-NOTICE.md](https://github.com/debpalash/VoiceStudio/blob/089f6ffa50c12139595b1753a598a9121f1053f2/LICENSE-NOTICE.md) · [package.json](https://github.com/debpalash/VoiceStudio/blob/089f6ffa50c12139595b1753a598a9121f1053f2/package.json) · [pyproject.toml](https://github.com/debpalash/VoiceStudio/blob/089f6ffa50c12139595b1753a598a9121f1053f2/pyproject.toml) · [cli/pyproject.toml](https://github.com/debpalash/VoiceStudio/blob/089f6ffa50c12139595b1753a598a9121f1053f2/cli/pyproject.toml) · [backend/main.py](https://github.com/debpalash/VoiceStudio/blob/089f6ffa50c12139595b1753a598a9121f1053f2/backend/main.py) · [cli/frozen_main.py](https://github.com/debpalash/VoiceStudio/blob/089f6ffa50c12139595b1753a598a9121f1053f2/cli/frozen_main.py) · [backend/mcp_server.py](https://github.com/debpalash/VoiceStudio/blob/089f6ffa50c12139595b1753a598a9121f1053f2/backend/mcp_server.py) · [tests/test_dots_tts.py](https://github.com/debpalash/VoiceStudio/blob/089f6ffa50c12139595b1753a598a9121f1053f2/tests/test_dots_tts.py) · [tests/test_ming_tts.py](https://github.com/debpalash/VoiceStudio/blob/089f6ffa50c12139595b1753a598a9121f1053f2/tests/test_ming_tts.py) · [scripts/bench_pipeline.py](https://github.com/debpalash/VoiceStudio/blob/089f6ffa50c12139595b1753a598a9121f1053f2/scripts/bench_pipeline.py) · [conftest.py](https://github.com/debpalash/VoiceStudio/blob/089f6ffa50c12139595b1753a598a9121f1053f2/conftest.py)

## R06 · [QwenLM/Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS/tree/022e286b98fbec7e1e916cb940cdf532cd9f488e)

PARTIALLY_VERIFIED · main · release NOT_VERIFIED · 4 caminhos de teste

Código Apache-2.0 · Pesos Base 0.6B e tokenizer Apache-2.0

Clonagem multilíngue via Python. Dependências principais incluem Torch, transformers, qwen-tts. Ambiente de interesse CUDA a medir.

OPTIONAL_PROVIDER · Prioridade 2. Ensaiar 0.6B isolado pelo conflito de versões e limite de memória.

[LICENSE](https://github.com/QwenLM/Qwen3-TTS/blob/022e286b98fbec7e1e916cb940cdf532cd9f488e/LICENSE) · [README.md](https://github.com/QwenLM/Qwen3-TTS/blob/022e286b98fbec7e1e916cb940cdf532cd9f488e/README.md) · [pyproject.toml](https://github.com/QwenLM/Qwen3-TTS/blob/022e286b98fbec7e1e916cb940cdf532cd9f488e/pyproject.toml) · [qwen_tts/__main__.py](https://github.com/QwenLM/Qwen3-TTS/blob/022e286b98fbec7e1e916cb940cdf532cd9f488e/qwen_tts/__main__.py) · [examples/test_model_12hz_base.py](https://github.com/QwenLM/Qwen3-TTS/blob/022e286b98fbec7e1e916cb940cdf532cd9f488e/examples/test_model_12hz_base.py) · [examples/test_model_12hz_custom_voice.py](https://github.com/QwenLM/Qwen3-TTS/blob/022e286b98fbec7e1e916cb940cdf532cd9f488e/examples/test_model_12hz_custom_voice.py) · [examples/test_model_12hz_voice_design.py](https://github.com/QwenLM/Qwen3-TTS/blob/022e286b98fbec7e1e916cb940cdf532cd9f488e/examples/test_model_12hz_voice_design.py) · [qwen_tts/inference/qwen3_tts_model.py](https://github.com/QwenLM/Qwen3-TTS/blob/022e286b98fbec7e1e916cb940cdf532cd9f488e/qwen_tts/inference/qwen3_tts_model.py) · [qwen_tts/inference/qwen3_tts_tokenizer.py](https://github.com/QwenLM/Qwen3-TTS/blob/022e286b98fbec7e1e916cb940cdf532cd9f488e/qwen_tts/inference/qwen3_tts_tokenizer.py) · [qwen_tts/__init__.py](https://github.com/QwenLM/Qwen3-TTS/blob/022e286b98fbec7e1e916cb940cdf532cd9f488e/qwen_tts/__init__.py)

## R07 · [meituan-longcat/LongCat-Video](https://github.com/meituan-longcat/LongCat-Video/tree/58eb336edc5c8c63389838727e40b8c18434e54e)

PARTIALLY_VERIFIED · main · release NOT_VERIFIED · 0 caminhos de teste

Código MIT · Pesos rever LongCat

Vídeo e avatar via scripts. Dependências principais incluem Torch, CUDA, diffusers. Ambiente de interesse GPU de grande memória.

BLOCKED · Prioridade 3. Custo de memória e direitos de pesos pendentes.

[LICENSE](https://github.com/meituan-longcat/LongCat-Video/blob/58eb336edc5c8c63389838727e40b8c18434e54e/LICENSE) · [README.md](https://github.com/meituan-longcat/LongCat-Video/blob/58eb336edc5c8c63389838727e40b8c18434e54e/README.md) · [requirements.txt](https://github.com/meituan-longcat/LongCat-Video/blob/58eb336edc5c8c63389838727e40b8c18434e54e/requirements.txt) · [requirements_avatar.txt](https://github.com/meituan-longcat/LongCat-Video/blob/58eb336edc5c8c63389838727e40b8c18434e54e/requirements_avatar.txt) · [run_demo_avatar_multi_audio_to_video.py](https://github.com/meituan-longcat/LongCat-Video/blob/58eb336edc5c8c63389838727e40b8c18434e54e/run_demo_avatar_multi_audio_to_video.py) · [run_demo_avatar_single_audio_to_video.py](https://github.com/meituan-longcat/LongCat-Video/blob/58eb336edc5c8c63389838727e40b8c18434e54e/run_demo_avatar_single_audio_to_video.py) · [longcat_video/pipeline_longcat_video.py](https://github.com/meituan-longcat/LongCat-Video/blob/58eb336edc5c8c63389838727e40b8c18434e54e/longcat_video/pipeline_longcat_video.py) · [longcat_video/pipeline_longcat_video_avatar.py](https://github.com/meituan-longcat/LongCat-Video/blob/58eb336edc5c8c63389838727e40b8c18434e54e/longcat_video/pipeline_longcat_video_avatar.py) · [longcat_video/modules/autoencoder_kl_wan.py](https://github.com/meituan-longcat/LongCat-Video/blob/58eb336edc5c8c63389838727e40b8c18434e54e/longcat_video/modules/autoencoder_kl_wan.py) · [longcat_video/modules/avatar/longcat_video_dit_avatar.py](https://github.com/meituan-longcat/LongCat-Video/blob/58eb336edc5c8c63389838727e40b8c18434e54e/longcat_video/modules/avatar/longcat_video_dit_avatar.py) · [run_streamlit.py](https://github.com/meituan-longcat/LongCat-Video/blob/58eb336edc5c8c63389838727e40b8c18434e54e/run_streamlit.py) · [run_demo_long_video.py](https://github.com/meituan-longcat/LongCat-Video/blob/58eb336edc5c8c63389838727e40b8c18434e54e/run_demo_long_video.py)

## R08 · [michael-borck/slide-stream](https://github.com/michael-borck/slide-stream/tree/e3b6c3ae9044f925838a87ae16be8a4a230cc577)

PARTIALLY_VERIFIED · main · v2.19.0 · 57 caminhos de teste

Código MIT · Pesos por motor

Slides narrados via CLI desktop. Dependências principais incluem Python, Tauri, TTS. Ambiente de interesse CPU ou GPU.

REFERENCE_IMPLEMENTATION · Prioridade 3. Separar roteiro e layout sem carregar motores cloud.

[LICENSE](https://github.com/michael-borck/slide-stream/blob/e3b6c3ae9044f925838a87ae16be8a4a230cc577/LICENSE) · [README.md](https://github.com/michael-borck/slide-stream/blob/e3b6c3ae9044f925838a87ae16be8a4a230cc577/README.md) · [pyproject.toml](https://github.com/michael-borck/slide-stream/blob/e3b6c3ae9044f925838a87ae16be8a4a230cc577/pyproject.toml) · [desktop/src-tauri/Cargo.toml](https://github.com/michael-borck/slide-stream/blob/e3b6c3ae9044f925838a87ae16be8a4a230cc577/desktop/src-tauri/Cargo.toml) · [tests/test_avatar.py](https://github.com/michael-borck/slide-stream/blob/e3b6c3ae9044f925838a87ae16be8a4a230cc577/tests/test_avatar.py) · [tests/test_tts_cloud.py](https://github.com/michael-borck/slide-stream/blob/e3b6c3ae9044f925838a87ae16be8a4a230cc577/tests/test_tts_cloud.py) · [tests/test_tts_floor.py](https://github.com/michael-borck/slide-stream/blob/e3b6c3ae9044f925838a87ae16be8a4a230cc577/tests/test_tts_floor.py) · [tests/test_code_render.py](https://github.com/michael-borck/slide-stream/blob/e3b6c3ae9044f925838a87ae16be8a4a230cc577/tests/test_code_render.py) · [tests/test_tts_voicebox.py](https://github.com/michael-borck/slide-stream/blob/e3b6c3ae9044f925838a87ae16be8a4a230cc577/tests/test_tts_voicebox.py) · [tests/test_avatar_engines.py](https://github.com/michael-borck/slide-stream/blob/e3b6c3ae9044f925838a87ae16be8a4a230cc577/tests/test_avatar_engines.py) · [tests/__init__.py](https://github.com/michael-borck/slide-stream/blob/e3b6c3ae9044f925838a87ae16be8a4a230cc577/tests/__init__.py) · [tests/conftest.py](https://github.com/michael-borck/slide-stream/blob/e3b6c3ae9044f925838a87ae16be8a4a230cc577/tests/conftest.py)

## R09 · [Comfy-Org/ComfyUI](https://github.com/Comfy-Org/ComfyUI/tree/42fcf290e59d10fc02f0ffeda9a2be8232402b88)

PARTIALLY_VERIFIED · master · v0.50.0 · 328 caminhos de teste

Código GPL-3.0 · Pesos por nó

Orquestração gráfica via HTTP. Dependências principais incluem Torch, aiohttp. Ambiente de interesse GPU opcional.

REFERENCE_IMPLEMENTATION · Prioridade 3. Aproveitar grafo sem executar nós externos.

[LICENSE](https://github.com/Comfy-Org/ComfyUI/blob/42fcf290e59d10fc02f0ffeda9a2be8232402b88/LICENSE) · [README.md](https://github.com/Comfy-Org/ComfyUI/blob/42fcf290e59d10fc02f0ffeda9a2be8232402b88/README.md) · [pyproject.toml](https://github.com/Comfy-Org/ComfyUI/blob/42fcf290e59d10fc02f0ffeda9a2be8232402b88/pyproject.toml) · [requirements.txt](https://github.com/Comfy-Org/ComfyUI/blob/42fcf290e59d10fc02f0ffeda9a2be8232402b88/requirements.txt) · [tests-unit/requirements.txt](https://github.com/Comfy-Org/ComfyUI/blob/42fcf290e59d10fc02f0ffeda9a2be8232402b88/tests-unit/requirements.txt) · [main.py](https://github.com/Comfy-Org/ComfyUI/blob/42fcf290e59d10fc02f0ffeda9a2be8232402b88/main.py) · [server.py](https://github.com/Comfy-Org/ComfyUI/blob/42fcf290e59d10fc02f0ffeda9a2be8232402b88/server.py) · [app/model_state.py](https://github.com/Comfy-Org/ComfyUI/blob/42fcf290e59d10fc02f0ffeda9a2be8232402b88/app/model_state.py) · [comfy/clip_model.py](https://github.com/Comfy-Org/ComfyUI/blob/42fcf290e59d10fc02f0ffeda9a2be8232402b88/comfy/clip_model.py) · [comfy/model_base.py](https://github.com/Comfy-Org/ComfyUI/blob/42fcf290e59d10fc02f0ffeda9a2be8232402b88/comfy/model_base.py) · [app/model_manager.py](https://github.com/Comfy-Org/ComfyUI/blob/42fcf290e59d10fc02f0ffeda9a2be8232402b88/app/model_manager.py) · [nodes.py](https://github.com/Comfy-Org/ComfyUI/blob/42fcf290e59d10fc02f0ffeda9a2be8232402b88/nodes.py)

## R10 · [MeiGen-AI/InfiniteTalk](https://github.com/MeiGen-AI/InfiniteTalk/tree/50aa0a94184315407a991ae804d9b58d6d311ba8)

PARTIALLY_VERIFIED · main · release NOT_VERIFIED · 0 caminhos de teste

Código Apache-2.0 · Pesos Wan e áudio

Vídeo guiado por áudio via Python. Dependências principais incluem Wan, Torch. Ambiente de interesse CUDA.

BLOCKED · Prioridade 3. Orçamento e cadeia de pesos não qualificados.

[README.md](https://github.com/MeiGen-AI/InfiniteTalk/blob/50aa0a94184315407a991ae804d9b58d6d311ba8/README.md) · [LICENSE.txt](https://github.com/MeiGen-AI/InfiniteTalk/blob/50aa0a94184315407a991ae804d9b58d6d311ba8/LICENSE.txt) · [requirements.txt](https://github.com/MeiGen-AI/InfiniteTalk/blob/50aa0a94184315407a991ae804d9b58d6d311ba8/requirements.txt) · [kokoro/model.py](https://github.com/MeiGen-AI/InfiniteTalk/blob/50aa0a94184315407a991ae804d9b58d6d311ba8/kokoro/model.py) · [kokoro/__main__.py](https://github.com/MeiGen-AI/InfiniteTalk/blob/50aa0a94184315407a991ae804d9b58d6d311ba8/kokoro/__main__.py) · [kokoro/pipeline.py](https://github.com/MeiGen-AI/InfiniteTalk/blob/50aa0a94184315407a991ae804d9b58d6d311ba8/kokoro/pipeline.py) · [wan/modules/model.py](https://github.com/MeiGen-AI/InfiniteTalk/blob/50aa0a94184315407a991ae804d9b58d6d311ba8/wan/modules/model.py) · [wan/modules/vace_model.py](https://github.com/MeiGen-AI/InfiniteTalk/blob/50aa0a94184315407a991ae804d9b58d6d311ba8/wan/modules/vace_model.py) · [wan/modules/multitalk_model.py](https://github.com/MeiGen-AI/InfiniteTalk/blob/50aa0a94184315407a991ae804d9b58d6d311ba8/wan/modules/multitalk_model.py) · [app.py](https://github.com/MeiGen-AI/InfiniteTalk/blob/50aa0a94184315407a991ae804d9b58d6d311ba8/app.py) · [generate_infinitetalk.py](https://github.com/MeiGen-AI/InfiniteTalk/blob/50aa0a94184315407a991ae804d9b58d6d311ba8/generate_infinitetalk.py)

## R11 · [OpenBMB/VoxCPM](https://github.com/OpenBMB/VoxCPM/tree/300e4260b509066151d623dc9c0aa922cf82232b)

PARTIALLY_VERIFIED · main · 2.0.3 · 10 caminhos de teste

Código Apache-2.0 · Pesos VoxCPM2 a conferir

Voz por referência via Python. Dependências principais incluem Torch, transformers. Ambiente de interesse CUDA.

BLOCKED · Prioridade 3. Alternativa ao Qwen com recomendação acima da VRAM local.

[LICENSE](https://github.com/OpenBMB/VoxCPM/blob/300e4260b509066151d623dc9c0aa922cf82232b/LICENSE) · [README.md](https://github.com/OpenBMB/VoxCPM/blob/300e4260b509066151d623dc9c0aa922cf82232b/README.md) · [pyproject.toml](https://github.com/OpenBMB/VoxCPM/blob/300e4260b509066151d623dc9c0aa922cf82232b/pyproject.toml) · [tests/test_model_utils.py](https://github.com/OpenBMB/VoxCPM/blob/300e4260b509066151d623dc9c0aa922cf82232b/tests/test_model_utils.py) · [src/voxcpm/modules/minicpm4/model.py](https://github.com/OpenBMB/VoxCPM/blob/300e4260b509066151d623dc9c0aa922cf82232b/src/voxcpm/modules/minicpm4/model.py) · [src/voxcpm/modules/locenc/local_encoder.py](https://github.com/OpenBMB/VoxCPM/blob/300e4260b509066151d623dc9c0aa922cf82232b/src/voxcpm/modules/locenc/local_encoder.py) · [app.py](https://github.com/OpenBMB/VoxCPM/blob/300e4260b509066151d623dc9c0aa922cf82232b/app.py) · [i18n.py](https://github.com/OpenBMB/VoxCPM/blob/300e4260b509066151d623dc9c0aa922cf82232b/i18n.py)

## R12 · [thewh1teagle/kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx/tree/7b80126c31069cb145a7abf3935f37dd9362a3c6)

PARTIALLY_VERIFIED · main · model-files-v1.1 · 9 caminhos de teste

Código MIT · Pesos ver avisos v2

Vozes prontas via Python. Dependências principais incluem ONNX Runtime, phonemizer. Ambiente de interesse Windows CPU.

CORE_INTEGRATION · Prioridade 1. Manter Alex e Dora sem supor clonagem pelo wrapper.

[LICENSE](https://github.com/thewh1teagle/kokoro-onnx/blob/7b80126c31069cb145a7abf3935f37dd9362a3c6/LICENSE) · [README.md](https://github.com/thewh1teagle/kokoro-onnx/blob/7b80126c31069cb145a7abf3935f37dd9362a3c6/README.md) · [pyproject.toml](https://github.com/thewh1teagle/kokoro-onnx/blob/7b80126c31069cb145a7abf3935f37dd9362a3c6/pyproject.toml) · [scripts/fetch_voices.py](https://github.com/thewh1teagle/kokoro-onnx/blob/7b80126c31069cb145a7abf3935f37dd9362a3c6/scripts/fetch_voices.py) · [examples/app.py](https://github.com/thewh1teagle/kokoro-onnx/blob/7b80126c31069cb145a7abf3935f37dd9362a3c6/examples/app.py) · [examples/play.py](https://github.com/thewh1teagle/kokoro-onnx/blob/7b80126c31069cb145a7abf3935f37dd9362a3c6/examples/play.py)

## R13 · [devhalf2/cutaway](https://github.com/devhalf2/cutaway/tree/89b3f855d8793695e914fa734834ea0d5b25b21d)

PARTIALLY_VERIFIED · master · v0.2.0 · 10 caminhos de teste

Código MIT · Pesos —

Captura determinística via JS. Dependências principais incluem Node, Playwright. Ambiente de interesse Windows CPU.

CORE_INTEGRATION · Prioridade 1. Preservar adaptação MIT e evitar troca de esquema.

[LICENSE](https://github.com/devhalf2/cutaway/blob/89b3f855d8793695e914fa734834ea0d5b25b21d/LICENSE) · [README.md](https://github.com/devhalf2/cutaway/blob/89b3f855d8793695e914fa734834ea0d5b25b21d/README.md) · [package.json](https://github.com/devhalf2/cutaway/blob/89b3f855d8793695e914fa734834ea0d5b25b21d/package.json) · [src/plan.mjs](https://github.com/devhalf2/cutaway/blob/89b3f855d8793695e914fa734834ea0d5b25b21d/src/plan.mjs) · [src/record.mjs](https://github.com/devhalf2/cutaway/blob/89b3f855d8793695e914fa734834ea0d5b25b21d/src/record.mjs) · [src/render.mjs](https://github.com/devhalf2/cutaway/blob/89b3f855d8793695e914fa734834ea0d5b25b21d/src/render.mjs) · [src/render/scene.mjs](https://github.com/devhalf2/cutaway/blob/89b3f855d8793695e914fa734834ea0d5b25b21d/src/render/scene.mjs) · [src/capture/record.mjs](https://github.com/devhalf2/cutaway/blob/89b3f855d8793695e914fa734834ea0d5b25b21d/src/capture/record.mjs) · [src/render/encoder.mjs](https://github.com/devhalf2/cutaway/blob/89b3f855d8793695e914fa734834ea0d5b25b21d/src/render/encoder.mjs) · [src/cli.mjs](https://github.com/devhalf2/cutaway/blob/89b3f855d8793695e914fa734834ea0d5b25b21d/src/cli.mjs)

## R14 · [FFmpeg/FFmpeg](https://github.com/FFmpeg/FFmpeg/tree/a8a6a53ee8e1017f8f0809e7a751f99cf8486d38)

PARTIALLY_VERIFIED · master · release NOT_VERIFIED · 7528 caminhos de teste

Código LGPL/GPL conforme configuração · Pesos —

Composição e inspeção via CLI. Dependências principais incluem C, codecs conforme build. Ambiente de interesse Windows CPU e NVENC.

CORE_INTEGRATION · Prioridade 1. Reusar binário verificado e revisar GPL antes de distribuir.

[README.md](https://github.com/FFmpeg/FFmpeg/blob/a8a6a53ee8e1017f8f0809e7a751f99cf8486d38/README.md) · [LICENSE.md](https://github.com/FFmpeg/FFmpeg/blob/a8a6a53ee8e1017f8f0809e7a751f99cf8486d38/LICENSE.md) · [COPYING.GPLv2](https://github.com/FFmpeg/FFmpeg/blob/a8a6a53ee8e1017f8f0809e7a751f99cf8486d38/COPYING.GPLv2) · [COPYING.GPLv3](https://github.com/FFmpeg/FFmpeg/blob/a8a6a53ee8e1017f8f0809e7a751f99cf8486d38/COPYING.GPLv3) · [configure](https://github.com/FFmpeg/FFmpeg/blob/a8a6a53ee8e1017f8f0809e7a751f99cf8486d38/configure) · [libavcodec/psymodel.c](https://github.com/FFmpeg/FFmpeg/blob/a8a6a53ee8e1017f8f0809e7a751f99cf8486d38/libavcodec/psymodel.c) · [libavcodec/brenderpix.c](https://github.com/FFmpeg/FFmpeg/blob/a8a6a53ee8e1017f8f0809e7a751f99cf8486d38/libavcodec/brenderpix.c) · [libavfilter/scene_sad.c](https://github.com/FFmpeg/FFmpeg/blob/a8a6a53ee8e1017f8f0809e7a751f99cf8486d38/libavfilter/scene_sad.c) · [fftools/ffplay_renderer.c](https://github.com/FFmpeg/FFmpeg/blob/a8a6a53ee8e1017f8f0809e7a751f99cf8486d38/fftools/ffplay_renderer.c) · [libavfilter/vf_drawtext.c](https://github.com/FFmpeg/FFmpeg/blob/a8a6a53ee8e1017f8f0809e7a751f99cf8486d38/libavfilter/vf_drawtext.c) · [libavfilter/vf_mergeplanes.c](https://github.com/FFmpeg/FFmpeg/blob/a8a6a53ee8e1017f8f0809e7a751f99cf8486d38/libavfilter/vf_mergeplanes.c) · [tests/utils.c](https://github.com/FFmpeg/FFmpeg/blob/a8a6a53ee8e1017f8f0809e7a751f99cf8486d38/tests/utils.c) · [libavutil/tx.c](https://github.com/FFmpeg/FFmpeg/blob/a8a6a53ee8e1017f8f0809e7a751f99cf8486d38/libavutil/tx.c)

## R15 · [remotion-dev/remotion](https://github.com/remotion-dev/remotion/tree/b6891efa79254b1f1fda7a2a93f32dd6d00ded14)

PARTIALLY_VERIFIED · main · v4.0.551 · 2148 caminhos de teste

Código Remotion License · Pesos —

Composição React via CLI. Dependências principais incluem Node, React. Ambiente de interesse CPU.

REJECTED_WITH_REASON · Prioridade 3. Termos específicos dispensáveis para composição local.

[README.md](https://github.com/remotion-dev/remotion/blob/b6891efa79254b1f1fda7a2a93f32dd6d00ded14/README.md) · [LICENSE.md](https://github.com/remotion-dev/remotion/blob/b6891efa79254b1f1fda7a2a93f32dd6d00ded14/LICENSE.md) · [package.json](https://github.com/remotion-dev/remotion/blob/b6891efa79254b1f1fda7a2a93f32dd6d00ded14/package.json) · [packages/cli/package.json](https://github.com/remotion-dev/remotion/blob/b6891efa79254b1f1fda7a2a93f32dd6d00ded14/packages/cli/package.json) · [packages/gif/package.json](https://github.com/remotion-dev/remotion/blob/b6891efa79254b1f1fda7a2a93f32dd6d00ded14/packages/gif/package.json) · [packages/lambda-go/models.go](https://github.com/remotion-dev/remotion/blob/b6891efa79254b1f1fda7a2a93f32dd6d00ded14/packages/lambda-go/models.go) · [packages/promo-pages/server.ts](https://github.com/remotion-dev/remotion/blob/b6891efa79254b1f1fda7a2a93f32dd6d00ded14/packages/promo-pages/server.ts) · [packages/template-audiogram/transcribe.ts](https://github.com/remotion-dev/remotion/blob/b6891efa79254b1f1fda7a2a93f32dd6d00ded14/packages/template-audiogram/transcribe.ts) · [packages/lambda-python/testclient_render_media.py](https://github.com/remotion-dev/remotion/blob/b6891efa79254b1f1fda7a2a93f32dd6d00ded14/packages/lambda-python/testclient_render_media.py) · [packages/lambda-python/testclient_render_still.py](https://github.com/remotion-dev/remotion/blob/b6891efa79254b1f1fda7a2a93f32dd6d00ded14/packages/lambda-python/testclient_render_still.py) · [packages/cli/src/render.tsx](https://github.com/remotion-dev/remotion/blob/b6891efa79254b1f1fda7a2a93f32dd6d00ded14/packages/cli/src/render.tsx) · [publish.ts](https://github.com/remotion-dev/remotion/blob/b6891efa79254b1f1fda7a2a93f32dd6d00ded14/publish.ts) · [pre-commit.ts](https://github.com/remotion-dev/remotion/blob/b6891efa79254b1f1fda7a2a93f32dd6d00ded14/pre-commit.ts)

## R16 · [ManimCommunity/manim](https://github.com/ManimCommunity/manim/tree/7c11535be64c452971bb05706e64eaa3f23dde8f)

PARTIALLY_VERIFIED · main · v0.22.1 · 490 caminhos de teste

Código MIT · Pesos —

Diagramas matemáticos via CLI. Dependências principais incluem Python, Cairo. Ambiente de interesse CPU.

OPTIONAL_PROVIDER · Prioridade 2. Importar resultado renderizado para evitar execução de Python de terceiros.

[LICENSE](https://github.com/ManimCommunity/manim/blob/7c11535be64c452971bb05706e64eaa3f23dde8f/LICENSE) · [README.md](https://github.com/ManimCommunity/manim/blob/7c11535be64c452971bb05706e64eaa3f23dde8f/README.md) · [LICENSE.community](https://github.com/ManimCommunity/manim/blob/7c11535be64c452971bb05706e64eaa3f23dde8f/LICENSE.community) · [pyproject.toml](https://github.com/ManimCommunity/manim/blob/7c11535be64c452971bb05706e64eaa3f23dde8f/pyproject.toml) · [manim/__main__.py](https://github.com/ManimCommunity/manim/blob/7c11535be64c452971bb05706e64eaa3f23dde8f/manim/__main__.py) · [manim/timeline.py](https://github.com/ManimCommunity/manim/blob/7c11535be64c452971bb05706e64eaa3f23dde8f/manim/timeline.py) · [tests/test_linear_transformation_scene.py](https://github.com/ManimCommunity/manim/blob/7c11535be64c452971bb05706e64eaa3f23dde8f/tests/test_linear_transformation_scene.py) · [manim/_run/record.py](https://github.com/ManimCommunity/manim/blob/7c11535be64c452971bb05706e64eaa3f23dde8f/manim/_run/record.py) · [manim/scene/scene.py](https://github.com/ManimCommunity/manim/blob/7c11535be64c452971bb05706e64eaa3f23dde8f/manim/scene/scene.py) · [manim/scene/zoomed_scene.py](https://github.com/ManimCommunity/manim/blob/7c11535be64c452971bb05706e64eaa3f23dde8f/manim/scene/zoomed_scene.py) · [manim/camera.py](https://github.com/ManimCommunity/manim/blob/7c11535be64c452971bb05706e64eaa3f23dde8f/manim/camera.py) · [manim/typing.py](https://github.com/ManimCommunity/manim/blob/7c11535be64c452971bb05706e64eaa3f23dde8f/manim/typing.py)

## R17 · [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/87de821f36dc62683944a45460bd3db536e90d9a)

PARTIALLY_VERIFIED · main · v0.10.75 · 4527 caminhos de teste

Código Apache-2.0 · Pesos —

Animação HTML via CLI. Dependências principais incluem Node, browser. Ambiente de interesse CPU.

OPTIONAL_PROVIDER · Prioridade 2. Importar vídeo pronto sem HTML ativo.

[LICENSE](https://github.com/heygen-com/hyperframes/blob/87de821f36dc62683944a45460bd3db536e90d9a/LICENSE) · [README.md](https://github.com/heygen-com/hyperframes/blob/87de821f36dc62683944a45460bd3db536e90d9a/README.md) · [package.json](https://github.com/heygen-com/hyperframes/blob/87de821f36dc62683944a45460bd3db536e90d9a/package.json) · [packages/cli/package.json](https://github.com/heygen-com/hyperframes/blob/87de821f36dc62683944a45460bd3db536e90d9a/packages/cli/package.json) · [packages/sdk/package.json](https://github.com/heygen-com/hyperframes/blob/87de821f36dc62683944a45460bd3db536e90d9a/packages/sdk/package.json) · [test-utils/renderCancellation.ts](https://github.com/heygen-com/hyperframes/blob/87de821f36dc62683944a45460bd3db536e90d9a/test-utils/renderCancellation.ts) · [packages/producer/we-render.mjs](https://github.com/heygen-com/hyperframes/blob/87de821f36dc62683944a45460bd3db536e90d9a/packages/producer/we-render.mjs) · [packages/studio/src/main.tsx](https://github.com/heygen-com/hyperframes/blob/87de821f36dc62683944a45460bd3db536e90d9a/packages/studio/src/main.tsx) · [packages/core/src/sceneParts.ts](https://github.com/heygen-com/hyperframes/blob/87de821f36dc62683944a45460bd3db536e90d9a/packages/core/src/sceneParts.ts) · [packages/producer/src/server.ts](https://github.com/heygen-com/hyperframes/blob/87de821f36dc62683944a45460bd3db536e90d9a/packages/producer/src/server.ts) · [packages/inspector/src/server.ts](https://github.com/heygen-com/hyperframes/blob/87de821f36dc62683944a45460bd3db536e90d9a/packages/inspector/src/server.ts) · [knip.config.ts](https://github.com/heygen-com/hyperframes/blob/87de821f36dc62683944a45460bd3db536e90d9a/knip.config.ts) · [scripts/contrast.ts](https://github.com/heygen-com/hyperframes/blob/87de821f36dc62683944a45460bd3db536e90d9a/scripts/contrast.ts)

## R18 · [jamiepine/voicebox](https://github.com/jamiepine/voicebox/tree/3448b18eb769349bf64a1e54737aa368a1446678)

PARTIALLY_VERIFIED · main · v0.7.3 · 130 caminhos de teste

Código MIT · Pesos por motor

Estúdio de vozes via API. Dependências principais incluem Python, Node, Torch. Ambiente de interesse GPU por motor.

REFERENCE_IMPLEMENTATION · Prioridade 3. Aproveitar perfis sem duplicar aplicação ou servidor.

[LICENSE](https://github.com/jamiepine/voicebox/blob/3448b18eb769349bf64a1e54737aa368a1446678/LICENSE) · [README.md](https://github.com/jamiepine/voicebox/blob/3448b18eb769349bf64a1e54737aa368a1446678/README.md) · [package.json](https://github.com/jamiepine/voicebox/blob/3448b18eb769349bf64a1e54737aa368a1446678/package.json) · [requirements.txt](https://github.com/jamiepine/voicebox/blob/3448b18eb769349bf64a1e54737aa368a1446678/requirements.txt) · [app/package.json](https://github.com/jamiepine/voicebox/blob/3448b18eb769349bf64a1e54737aa368a1446678/app/package.json) · [backend/main.py](https://github.com/jamiepine/voicebox/blob/3448b18eb769349bf64a1e54737aa368a1446678/backend/main.py) · [backend/models.py](https://github.com/jamiepine/voicebox/blob/3448b18eb769349bf64a1e54737aa368a1446678/backend/models.py) · [backend/server.py](https://github.com/jamiepine/voicebox/blob/3448b18eb769349bf64a1e54737aa368a1446678/backend/server.py) · [app/src/main.tsx](https://github.com/jamiepine/voicebox/blob/3448b18eb769349bf64a1e54737aa368a1446678/app/src/main.tsx) · [web/src/main.tsx](https://github.com/jamiepine/voicebox/blob/3448b18eb769349bf64a1e54737aa368a1446678/web/src/main.tsx) · [tauri/src/main.tsx](https://github.com/jamiepine/voicebox/blob/3448b18eb769349bf64a1e54737aa368a1446678/tauri/src/main.tsx) · [backend/app.py](https://github.com/jamiepine/voicebox/blob/3448b18eb769349bf64a1e54737aa368a1446678/backend/app.py)

## R19 · [antgroup/echomimic_v3](https://github.com/antgroup/echomimic_v3/tree/7e89489ca51c0d008fc1963ec6c03fc5bd0b9397)

PARTIALLY_VERIFIED · main · release NOT_VERIFIED · 0 caminhos de teste

Código Apache-2.0 · Pesos Wan e auxiliares

Retrato animado via Python. Dependências principais incluem Wan, Torch. Ambiente de interesse CUDA.

BLOCKED · Prioridade 3. VRAM e artefatos adicionais sem homologação.

[README.md](https://github.com/antgroup/echomimic_v3/blob/7e89489ca51c0d008fc1963ec6c03fc5bd0b9397/README.md) · [LICENSE.txt](https://github.com/antgroup/echomimic_v3/blob/7e89489ca51c0d008fc1963ec6c03fc5bd0b9397/LICENSE.txt) · [requirements.txt](https://github.com/antgroup/echomimic_v3/blob/7e89489ca51c0d008fc1963ec6c03fc5bd0b9397/requirements.txt) · [src/wan_text_encoder.py](https://github.com/antgroup/echomimic_v3/blob/7e89489ca51c0d008fc1963ec6c03fc5bd0b9397/src/wan_text_encoder.py) · [src/wan_image_encoder.py](https://github.com/antgroup/echomimic_v3/blob/7e89489ca51c0d008fc1963ec6c03fc5bd0b9397/src/wan_image_encoder.py) · [src/pipeline_wan_fun_inpaint_audio.py](https://github.com/antgroup/echomimic_v3/blob/7e89489ca51c0d008fc1963ec6c03fc5bd0b9397/src/pipeline_wan_fun_inpaint_audio.py) · [src/pipeline_wan_fun_inpaint_audio_2512.py](https://github.com/antgroup/echomimic_v3/blob/7e89489ca51c0d008fc1963ec6c03fc5bd0b9397/src/pipeline_wan_fun_inpaint_audio_2512.py) · [app.py](https://github.com/antgroup/echomimic_v3/blob/7e89489ca51c0d008fc1963ec6c03fc5bd0b9397/app.py) · [app_mm.py](https://github.com/antgroup/echomimic_v3/blob/7e89489ca51c0d008fc1963ec6c03fc5bd0b9397/app_mm.py)

## R20 · [OpenTalker/SadTalker](https://github.com/OpenTalker/SadTalker/tree/ede53c597821f74383b1e5d4d217b1a18d36197d)

PARTIALLY_VERIFIED · main · v0.0.2-rc · 12 caminhos de teste

Código Apache-2.0 com terceiros · Pesos checkpoints e terceiros pendentes

Cabeça falante via CLI. Dependências principais incluem Torch, face alignment. Ambiente de interesse CUDA a medir.

OPTIONAL_PROVIDER · Prioridade 2. Candidato isolado condicionado aos direitos e sincronismo.

[LICENSE](https://github.com/OpenTalker/SadTalker/blob/ede53c597821f74383b1e5d4d217b1a18d36197d/LICENSE) · [README.md](https://github.com/OpenTalker/SadTalker/blob/ede53c597821f74383b1e5d4d217b1a18d36197d/README.md) · [requirements.txt](https://github.com/OpenTalker/SadTalker/blob/ede53c597821f74383b1e5d4d217b1a18d36197d/requirements.txt) · [requirements3d.txt](https://github.com/OpenTalker/SadTalker/blob/ede53c597821f74383b1e5d4d217b1a18d36197d/requirements3d.txt) · [requirements-py311.txt](https://github.com/OpenTalker/SadTalker/blob/ede53c597821f74383b1e5d4d217b1a18d36197d/requirements-py311.txt) · [inference.py](https://github.com/OpenTalker/SadTalker/blob/ede53c597821f74383b1e5d4d217b1a18d36197d/inference.py) · [tests/test_maintenance.py](https://github.com/OpenTalker/SadTalker/blob/ede53c597821f74383b1e5d4d217b1a18d36197d/tests/test_maintenance.py) · [tests/test_render_modes.py](https://github.com/OpenTalker/SadTalker/blob/ede53c597821f74383b1e5d4d217b1a18d36197d/tests/test_render_modes.py) · [tests/test_inference_options.py](https://github.com/OpenTalker/SadTalker/blob/ede53c597821f74383b1e5d4d217b1a18d36197d/tests/test_inference_options.py) · [src/generate_facerender_batch.py](https://github.com/OpenTalker/SadTalker/blob/ede53c597821f74383b1e5d4d217b1a18d36197d/src/generate_facerender_batch.py) · [src/utils/model2safetensor.py](https://github.com/OpenTalker/SadTalker/blob/ede53c597821f74383b1e5d4d217b1a18d36197d/src/utils/model2safetensor.py) · [predict.py](https://github.com/OpenTalker/SadTalker/blob/ede53c597821f74383b1e5d4d217b1a18d36197d/predict.py) · [launcher.py](https://github.com/OpenTalker/SadTalker/blob/ede53c597821f74383b1e5d4d217b1a18d36197d/launcher.py)

## R21 · [resemble-ai/chatterbox](https://github.com/resemble-ai/chatterbox/tree/cc812d31d4a9b05452a1b906b086f5417a4cbd4a)

PARTIALLY_VERIFIED · master · v0.1.2 · 1 caminhos de teste

Código MIT · Pesos por variante

Clonagem alternativa via Python. Dependências principais incluem Torch, transformers. Ambiente de interesse CUDA.

OPTIONAL_PROVIDER · Prioridade 2. Avaliar voz pt-BR sem baixar variante incorreta.

[LICENSE](https://github.com/resemble-ai/chatterbox/blob/cc812d31d4a9b05452a1b906b086f5417a4cbd4a/LICENSE) · [README.md](https://github.com/resemble-ai/chatterbox/blob/cc812d31d4a9b05452a1b906b086f5417a4cbd4a/README.md) · [pyproject.toml](https://github.com/resemble-ai/chatterbox/blob/cc812d31d4a9b05452a1b906b086f5417a4cbd4a/pyproject.toml) · [example_tts.py](https://github.com/resemble-ai/chatterbox/blob/cc812d31d4a9b05452a1b906b086f5417a4cbd4a/example_tts.py) · [gradio_tts_app.py](https://github.com/resemble-ai/chatterbox/blob/cc812d31d4a9b05452a1b906b086f5417a4cbd4a/gradio_tts_app.py) · [example_tts_nano.py](https://github.com/resemble-ai/chatterbox/blob/cc812d31d4a9b05452a1b906b086f5417a4cbd4a/example_tts_nano.py) · [example_tts_turbo.py](https://github.com/resemble-ai/chatterbox/blob/cc812d31d4a9b05452a1b906b086f5417a4cbd4a/example_tts_turbo.py) · [gradio_tts_turbo_app.py](https://github.com/resemble-ai/chatterbox/blob/cc812d31d4a9b05452a1b906b086f5417a4cbd4a/gradio_tts_turbo_app.py) · [src/chatterbox/tts.py](https://github.com/resemble-ai/chatterbox/blob/cc812d31d4a9b05452a1b906b086f5417a4cbd4a/src/chatterbox/tts.py) · [example_vc.py](https://github.com/resemble-ai/chatterbox/blob/cc812d31d4a9b05452a1b906b086f5417a4cbd4a/example_vc.py)

## R22 · [brentlaster/ai-avatar-studio](https://github.com/brentlaster/ai-avatar-studio/tree/ca324abd3b4175773bc529c8e1605abdc350ebc5)

PARTIALLY_VERIFIED · main · release NOT_VERIFIED · 4 caminhos de teste

Código GPL-3.0 · Pesos Coqui e avatar

Pipeline de avatar via scripts. Dependências principais incluem Python, Coqui, SadTalker. Ambiente de interesse CUDA.

REFERENCE_IMPLEMENTATION · Prioridade 3. Referência de estágios sem incorporar cópias e pesos.

[LICENSE](https://github.com/brentlaster/ai-avatar-studio/blob/ca324abd3b4175773bc529c8e1605abdc350ebc5/LICENSE) · [README.md](https://github.com/brentlaster/ai-avatar-studio/blob/ca324abd3b4175773bc529c8e1605abdc350ebc5/README.md) · [requirements.txt](https://github.com/brentlaster/ai-avatar-studio/blob/ca324abd3b4175773bc529c8e1605abdc350ebc5/requirements.txt) · [SadTalker/requirements.txt](https://github.com/brentlaster/ai-avatar-studio/blob/ca324abd3b4175773bc529c8e1605abdc350ebc5/SadTalker/requirements.txt) · [SadTalker/requirements3d.txt](https://github.com/brentlaster/ai-avatar-studio/blob/ca324abd3b4175773bc529c8e1605abdc350ebc5/SadTalker/requirements3d.txt) · [pipeline.py](https://github.com/brentlaster/ai-avatar-studio/blob/ca324abd3b4175773bc529c8e1605abdc350ebc5/pipeline.py) · [run_coqui_tts.py](https://github.com/brentlaster/ai-avatar-studio/blob/ca324abd3b4175773bc529c8e1605abdc350ebc5/run_coqui_tts.py) · [SadTalker/inference.py](https://github.com/brentlaster/ai-avatar-studio/blob/ca324abd3b4175773bc529c8e1605abdc350ebc5/SadTalker/inference.py) · [SadTalker/src/generate_facerender_batch.py](https://github.com/brentlaster/ai-avatar-studio/blob/ca324abd3b4175773bc529c8e1605abdc350ebc5/SadTalker/src/generate_facerender_batch.py) · [SadTalker/src/utils/model2safetensor.py](https://github.com/brentlaster/ai-avatar-studio/blob/ca324abd3b4175773bc529c8e1605abdc350ebc5/SadTalker/src/utils/model2safetensor.py) · [SadTalker/src/audio2pose_models/audio_encoder.py](https://github.com/brentlaster/ai-avatar-studio/blob/ca324abd3b4175773bc529c8e1605abdc350ebc5/SadTalker/src/audio2pose_models/audio_encoder.py) · [app.py](https://github.com/brentlaster/ai-avatar-studio/blob/ca324abd3b4175773bc529c8e1605abdc350ebc5/app.py) · [config.py](https://github.com/brentlaster/ai-avatar-studio/blob/ca324abd3b4175773bc529c8e1605abdc350ebc5/config.py)

## R23 · [PunithVT/ai-avatar-system](https://github.com/PunithVT/ai-avatar-system/tree/b1d2ac22d4370a19077d65fa3136555d114c18eb)

PARTIALLY_VERIFIED · main · release NOT_VERIFIED · 48 caminhos de teste

Código MIT · Pesos por motor

Portal de avatar via web. Dependências principais incluem Python, API, Node. Ambiente de interesse GPU por motor.

REFERENCE_IMPLEMENTATION · Prioridade 3. Evitar persistência de biometria e serviços adicionais.

[LICENSE](https://github.com/PunithVT/ai-avatar-system/blob/b1d2ac22d4370a19077d65fa3136555d114c18eb/LICENSE) · [README.md](https://github.com/PunithVT/ai-avatar-system/blob/b1d2ac22d4370a19077d65fa3136555d114c18eb/README.md) · [frontend/package.json](https://github.com/PunithVT/ai-avatar-system/blob/b1d2ac22d4370a19077d65fa3136555d114c18eb/frontend/package.json) · [backend/requirements.txt](https://github.com/PunithVT/ai-avatar-system/blob/b1d2ac22d4370a19077d65fa3136555d114c18eb/backend/requirements.txt) · [backend/requirements-dev.txt](https://github.com/PunithVT/ai-avatar-system/blob/b1d2ac22d4370a19077d65fa3136555d114c18eb/backend/requirements-dev.txt) · [backend/main.py](https://github.com/PunithVT/ai-avatar-system/blob/b1d2ac22d4370a19077d65fa3136555d114c18eb/backend/main.py) · [backend/app/models.py](https://github.com/PunithVT/ai-avatar-system/blob/b1d2ac22d4370a19077d65fa3136555d114c18eb/backend/app/models.py) · [backend/tests/test_avatars.py](https://github.com/PunithVT/ai-avatar-system/blob/b1d2ac22d4370a19077d65fa3136555d114c18eb/backend/tests/test_avatars.py) · [backend/tests/test_tts_engines.py](https://github.com/PunithVT/ai-avatar-system/blob/b1d2ac22d4370a19077d65fa3136555d114c18eb/backend/tests/test_tts_engines.py) · [frontend/hooks/useAvatarPlayer.ts](https://github.com/PunithVT/ai-avatar-system/blob/b1d2ac22d4370a19077d65fa3136555d114c18eb/frontend/hooks/useAvatarPlayer.ts) · [frontend/components/AvatarList.tsx](https://github.com/PunithVT/ai-avatar-system/blob/b1d2ac22d4370a19077d65fa3136555d114c18eb/frontend/components/AvatarList.tsx) · [scripts/seed_demo.py](https://github.com/PunithVT/ai-avatar-system/blob/b1d2ac22d4370a19077d65fa3136555d114c18eb/scripts/seed_demo.py)

## R24 · [duixcom/Duix-Avatar](https://github.com/duixcom/Duix-Avatar/tree/1328feb5871448c8fa3d0e45b3bbc87e7c1d458a)

PARTIALLY_VERIFIED · main · v1.0.6 · 0 caminhos de teste

Código Duix Community · Pesos termos próprios

Avatar desktop via GUI. Dependências principais incluem Electron, Vite. Ambiente de interesse desktop.

REJECTED_WITH_REASON · Prioridade 3. Licença comunitária e motor não qualificado.

[LICENSE](https://github.com/duixcom/Duix-Avatar/blob/1328feb5871448c8fa3d0e45b3bbc87e7c1d458a/LICENSE) · [README.md](https://github.com/duixcom/Duix-Avatar/blob/1328feb5871448c8fa3d0e45b3bbc87e7c1d458a/README.md) · [package.json](https://github.com/duixcom/Duix-Avatar/blob/1328feb5871448c8fa3d0e45b3bbc87e7c1d458a/package.json) · [electron.vite.config.mjs](https://github.com/duixcom/Duix-Avatar/blob/1328feb5871448c8fa3d0e45b3bbc87e7c1d458a/electron.vite.config.mjs)

## R25 · [ollama/ollama](https://github.com/ollama/ollama/tree/09eb4b80afb0ea8b8cb321362421c0c16d0451f9)

PARTIALLY_VERIFIED · main · v0.40.26 · 770 caminhos de teste

Código MIT · Pesos por modelo

Inferência de LLM via CLI e HTTP. Dependências principais incluem Go, Cobra, Gin. Ambiente de interesse CPU ou GPU.

REJECTED_WITH_REASON · Prioridade 3. Codex já produz EDL e outro servidor disputaria VRAM.

[LICENSE](https://github.com/ollama/ollama/blob/09eb4b80afb0ea8b8cb321362421c0c16d0451f9/LICENSE) · [README.md](https://github.com/ollama/ollama/blob/09eb4b80afb0ea8b8cb321362421c0c16d0451f9/README.md) · [go.mod](https://github.com/ollama/ollama/blob/09eb4b80afb0ea8b8cb321362421c0c16d0451f9/go.mod) · [app/ui/app/package.json](https://github.com/ollama/ollama/blob/09eb4b80afb0ea8b8cb321362421c0c16d0451f9/app/ui/app/package.json) · [main.go](https://github.com/ollama/ollama/blob/09eb4b80afb0ea8b8cb321362421c0c16d0451f9/main.go) · [llm/server.go](https://github.com/ollama/ollama/blob/09eb4b80afb0ea8b8cb321362421c0c16d0451f9/llm/server.go) · [agent/model.go](https://github.com/ollama/ollama/blob/09eb4b80afb0ea8b8cb321362421c0c16d0451f9/agent/model.go) · [create/plan.go](https://github.com/ollama/ollama/blob/09eb4b80afb0ea8b8cb321362421c0c16d0451f9/create/plan.go) · [server/model.go](https://github.com/ollama/ollama/blob/09eb4b80afb0ea8b8cb321362421c0c16d0451f9/server/model.go) · [cmd/editor_unix.go](https://github.com/ollama/ollama/blob/09eb4b80afb0ea8b8cb321362421c0c16d0451f9/cmd/editor_unix.go) · [mlx/io.go](https://github.com/ollama/ollama/blob/09eb4b80afb0ea8b8cb321362421c0c16d0451f9/mlx/io.go)
