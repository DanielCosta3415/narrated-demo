# Componentes de terceiros do Narrated Demo Studio — AI Video Production, Voice & Virtual Presenters

O código adaptado de Cutaway v0.2.0 mantém a licença e o copyright em `plugins/narrated-demo/skills/narrated-demo/scripts/cutaway/LICENSE`.

Os downloads do instalador não passam a ser MIT: uv e Node têm suas licenças próprias; Playwright e ONNX Runtime são Apache-2.0/MIT conforme o componente; Kokoro-82M declara Apache-2.0. Consulte também os termos e as atribuições das vozes na origem. FFmpeg compilado com libx264 pode ser GPL. Não redistribua os binários sob a licença deste código.

- https://github.com/half144/cutaway
- https://github.com/astral-sh/uv
- https://nodejs.org/en/about/previous-releases
- https://github.com/microsoft/playwright
- https://github.com/thewh1teagle/kokoro-onnx
- https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md
- https://ffmpeg.org/legal.html

O [instalador do plugin](plugins/narrated-demo/installer/Install.ps1) fixa FFmpeg e FFprobe na [build Gyan 9.0.2 essentials](https://github.com/GyanD/codexffmpeg/releases/tag/9.0.2), GPLv3. Consulte a [procedência da compilação](https://www.gyan.dev/ffmpeg/builds/). O ZIP baixado mantém LICENSE e documentação. Esses binários ficam fora da distribuição MIT.

Kokoro e vetores Dora (`pf_dora`)/Alex (`pm_alex`) são baixados da release upstream e ficam fora do pacote de código. Consulte o model card e VOICES.md: MIT do wrapper não substitui termos do modelo e seus componentes. Phonemizer/espeak-ng têm componentes GPL e permanecem separados, com seus metadados/licenças no ambiente baixado. Segoe UI é uma fonte do Windows e não está incluída.

Documentação técnica não substitui parecer jurídico. Não prometemos direitos sobre pessoas, dados de treinamento ou uso indevido de vozes.

## Componentes opcionais do Studio 3.0.0

A [triagem de 25 projetos](docs/research/REPOSITORY-INVENTORY.md) registra candidatos e referências históricas. Para auditar os arquivos locais usados pelo Studio, consulte os seguintes registros.

- O [laboratório de voz](experiments/voice/README.md) identifica Qwen3-TTS Base 0.6B, qwen-tts, PyTorch, torchaudio e a adaptação local do wrapper SoX. O [manifesto de pesos](experiments/voice/weights.json) e o [inventário do ambiente observado](experiments/voice/observed.txt) têm funções distintas. Para produção com [QwenClone](studio/clone.py), consulte o [preparo de referências e o contrato de autorização](docs/REFERENCIAS.md) antes de fornecer voz ou retrato.
- O modo de relevo usa [componentes gráficos](studio/graphics.json). O modo neural depende das [revisões de código e pesos do LivePortrait](studio/liveportrait.json). A [nota de procedência](docs/NEURAL.md) identifica as origens e a licença consultada.
- O [preparo de modelos de movimento](tools/prepare_motion.py) distingue a conversão do LAM pela Myned AI para [animação](studio/lam.py), o Face Landmarker do MediaPipe para [preparo da foto](tools/prepare_photo.py) e [avaliação](tools/face_qa.py) e o NVIDIA Audio2Face-3D Claire para um [ensaio separado](docs/A2F.md). O aceite de termos desse ensaio foi específico do operador.

Os hashes verificam a integridade dos arquivos. Confirme os termos de cada componente e dos respectivos pesos antes de usá-los ou redistribuí-los.

## Mapas da documentação

Os [mapas de sequência](docs/ARQUITETURA.md) usam o visualizador do [Archify 3.4.0, revisão 61a8366](https://github.com/tt-a1i/archify/tree/61a8366a3cb50b2c6c69a0b9570adce324bcce15/archify). As sequências foram escritas para este projeto. Ao copiar os HTMLs, preserve a [licença Apache](docs/atlas/LICENSE.txt), a [licença MIT histórica](docs/atlas/LICENSE-MIT.txt), o [aviso de atribuição](docs/atlas/NOTICE.txt) e os [avisos de terceiros](docs/atlas/THIRD_PARTY_NOTICES.txt). O visualizador é independente do runtime de captura.

## Bibliotecas nativas do Windows

Se a biblioteca de sistema for anterior à família 14.40, o seletor local procura Microsoft VCLibs Desktop x64 já instalado e verifica o publicador e a assinatura antes de carregar uma versão mais nova de msvcp140.dll no processo. Nenhuma DLL do Windows é redistribuída pelo projeto.
