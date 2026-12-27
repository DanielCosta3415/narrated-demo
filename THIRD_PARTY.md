# Componentes de terceiros do Narrated Demo Studio — AI Video Production, Voice & Virtual Presenters

Na versão 3.1.0, o pacote de código inclui o plugin de captura, a CLI de slides narrados e os mapas de documentação. Os pesos dos modelos e os executáveis do runtime são obtidos separadamente. A [licença do projeto](LICENSE) cobre o código próprio. Preserve os avisos dos componentes de terceiros ao copiar ou adaptar o pacote.

## Captura e slides com Kokoro

O código adaptado de [Cutaway v0.2.0](https://github.com/half144/cutaway) acompanha a [licença MIT e o copyright de half144](plugins/narrated-demo/skills/narrated-demo/scripts/cutaway/LICENSE). As [notas do plugin](plugins/narrated-demo/skills/narrated-demo/references/licenses.md) descrevem as adaptações.

Confira as versões do ambiente nos arquivos de dependências de [Python](plugins/narrated-demo/dependencies/requirements.lock) e [npm](plugins/narrated-demo/dependencies/package-lock.json). O [uv](https://github.com/astral-sh/uv), o Python, o [Node.js](https://nodejs.org/en/about/previous-releases) e o Chromium mantêm seus próprios avisos. O [Playwright](https://github.com/microsoft/playwright) usa Apache-2.0 e o [ONNX Runtime](https://github.com/microsoft/onnxruntime) usa MIT. Verifique também as licenças das dependências transitivas no ambiente instalado.

O [instalador do plugin](plugins/narrated-demo/installer/Install.ps1) fixa FFmpeg e FFprobe na [compilação Gyan 9.0.2 essentials](https://github.com/GyanD/codexffmpeg/releases/tag/9.0.2), GPLv3. Consulte a [procedência da compilação](https://www.gyan.dev/ffmpeg/builds/), os avisos do arquivo baixado e as [orientações do FFmpeg](https://ffmpeg.org/legal.html) antes de redistribuir binários.

O instalador baixa `kokoro-v1.0.onnx` e `voices-v1.0.bin` da [release model-files-v1.1](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.1). Os [perfis do plugin](plugins/narrated-demo/skills/narrated-demo/assets/voices.json) selecionam Dora (`pf_dora`) e Alex (`pm_alex`). Consulte separadamente a licença MIT do [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx), a declaração Apache-2.0 do [modelo Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) e as [atribuições das vozes](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md). Phonemizer e eSpeak NG incluem componentes GPL no runtime. A fonte Segoe UI pertence ao ambiente Windows e fica fora do pacote.

Documentação técnica não substitui parecer jurídico. Não prometemos direitos sobre pessoas, dados de treinamento ou uso indevido de vozes.

## Recursos experimentais opcionais

A [triagem de 25 projetos](docs/research/REPOSITORY-INVENTORY.md) registra candidatos e referências históricas. Os fluxos de clonagem, retrato e GPU exigem preparação adicional. Verifique a compatibilidade e os termos dos drivers, das bibliotecas CUDA e do codificador NVENC quando aplicáveis. Os slides Kokoro com `libx264` podem ser produzidos na CPU.

- O [laboratório de voz](experiments/voice/README.md) identifica Qwen3-TTS Base 0.6B, qwen-tts, PyTorch, torchaudio e a adaptação local do wrapper SoX. O [manifesto de pesos](experiments/voice/weights.json) e o [inventário do ambiente observado](experiments/voice/observed.txt) têm funções distintas. Para produção com [QwenClone](studio/clone.py), consulte o [preparo de referências e o contrato de autorização](docs/REFERENCIAS.md) antes de fornecer voz ou retrato.
- O modo de relevo usa [ModernGL e glcontext](studio/graphics.json). O modo neural depende das [revisões de código e pesos do LivePortrait](studio/liveportrait.json). A [nota de procedência](docs/NEURAL.md) identifica as origens e a licença consultada. O código externo e os pesos do LivePortrait ficam fora do pacote.
- O [preparo de modelos de movimento](tools/prepare_motion.py) distingue a conversão do LAM pela Myned AI para [animação](studio/lam.py), o Face Landmarker do MediaPipe para [preparo da foto](tools/prepare_photo.py) e [avaliação](tools/face_qa.py) e o NVIDIA Audio2Face-3D Claire para um [ensaio separado](docs/A2F.md). O aceite de termos desse ensaio foi específico do operador.

Os hashes verificam a integridade dos arquivos. Confirme os termos de cada componente e dos respectivos pesos antes de usá-los ou redistribuí-los.

## Mapas da documentação

Os [mapas de sequência](docs/ARQUITETURA.md) usam o visualizador do [Archify 3.4.0, revisão 61a8366](https://github.com/tt-a1i/archify/tree/61a8366a3cb50b2c6c69a0b9570adce324bcce15/archify). As sequências foram escritas para este projeto. Ao copiar os HTMLs, preserve a [licença Apache](docs/atlas/LICENSE.txt), a [licença MIT histórica](docs/atlas/LICENSE-MIT.txt), o [aviso de atribuição](docs/atlas/NOTICE.txt) e os [avisos de terceiros](docs/atlas/THIRD_PARTY_NOTICES.txt). O visualizador é independente do runtime de captura.

## Bibliotecas nativas do Windows

Se a biblioteca de sistema for anterior à família 14.40, o seletor local procura Microsoft VCLibs Desktop x64 já instalado e verifica o publicador e a assinatura antes de carregar uma versão mais nova de msvcp140.dll no processo. Nenhuma DLL do Windows é redistribuída pelo projeto.
