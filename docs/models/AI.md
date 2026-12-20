# M1-S26 · Voz e apresentador virtual

Inspeção estática de 20/12/2026 para A00. Base local 224dfc6. Escopo A04, A07, A08, A10–A12. Cada link de código aponta à revisão consultada. Cartões de pesos são referências mutáveis, sem validação de bytes ou da cadeia de redistribuição. Não houve instalação, execução de provedores, chamadas de inferência, coleta de identidade ou ensaio perceptivo. Compatibilidade prática, qualidade e desempenho locais permanecem **NOT_VERIFIED**. A classificação preliminar abaixo orienta a escolha de experimentos.

## Decisões para esta máquina

A00 observou via nvidia-smi uma RTX 4050 Laptop com 6.141 MiB totais, driver 566.36, e cerca de 10,7 GB livres em C. Memória livre durante inferência, suporte de cada wheel CUDA e WSL2 permanecem incertos. As estimativas de autores não são mínimos certificados. Executar TTS, ASR e avatar em série e liberar o processo entre etapas. Preservar Kokoro com Dora e Alex como opção explícita. Nunca substituir uma identidade ou um idioma sem autorização.

| ID | Disposição proposta | Motivo e condição de reavaliação |
|---|---|---|
| R05 | LOCAL_SERVICE | Contratos úteis. Ativação depende de serviço local controlado, licença, disco, autenticação e teste de isolamento. |
| R06 | OPTIONAL_PROVIDER | Ensaiar primeiro 0.6B Base em processo isolado quando houver recursos. Medir 1.7B nas mesmas condições. |
| R07 | BLOCKED | Modelo pesado, dependência de NCCL e auxiliares. Exigir ambiente validado, espaço, licenças e teste curto antes de selecionar. |
| R10 | BLOCKED | Alternativa com vídeo de referência. Falta comprovar orçamento da pilha de 14B e termos auxiliares. |
| R11 | OPTIONAL_PROVIDER | Referência para prosódia e clonagem, fora do orçamento indicado pelo autor para VoxCPM2. |
| R19 | BLOCKED | Caminho publicado de 12 GB excede a placa observada. |
| R20 | OPTIONAL_PROVIDER | Candidato para ensaio em CPU após revisão dos modelos auxiliares. Adequação de movimento pendente. |
| R21 | REFERENCE_IMPLEMENTATION | Comparador PT-BR de interesse, sem garantia de manutenção. |

## Voz

### R05 · VoiceStudio

O [roteador HTTP](https://github.com/debpalash/VoiceStudio/blob/9a4bdeb85c02bdc60c7f1378c03da728a2177d3e/backend/api/routers/openai_compat.py) expõe GET /v1/audio/voices e POST /v1/audio/speech. Em SpeechRequest pedir explicitamente model qwen3-tts, voice como ID de perfil autorizado, input limitado, language pt, speed 1 e response_format wav. Recusar aliases que selecionam a engine ativa. Confirmar versão, engine realmente instalada e saída no recebimento. Consultar [descoberta](https://github.com/debpalash/VoiceStudio/blob/9a4bdeb85c02bdc60c7f1378c03da728a2177d3e/docs/speech-platform.md) em /.well-known/voicestudio-speech, sem tratar inventário como instalação. A [autenticação](https://github.com/debpalash/VoiceStudio/blob/9a4bdeb85c02bdc60c7f1378c03da728a2177d3e/docs/api-auth.md) aceita Bearer. Proposta de cliente restrita a 127.0.0.1:3900, sem proxy, redirects, chave no projeto ou logs. Loopback não prova que o serviço esteja offline. Bloquear operação se a política de saída, backend local e ativos instalados não forem demonstrados.

POST /v1/audio/transcriptions recebe multipart. Pedir verbose_json e timestamp_granularities[] word e segment. O roteador passa word_timestamps ao backend. Verificar presença, ordem, valores finitos e limites de tempo antes de gerar legendas. Não fabricar palavras alinhadas a partir de segmentos. [Whisper PyTorch](https://github.com/debpalash/VoiceStudio/blob/9a4bdeb85c02bdc60c7f1378c03da728a2177d3e/docs/engines/pytorch-whisper.md) prevê Windows e admite troca para CPU em pressão de memória. Registrar o dispositivo real. As rotas gerais podem carregar ou baixar modelos. O caminho específico Qwen no catálogo declara geração sem download.

O [MCP](https://github.com/debpalash/VoiceStudio/blob/9a4bdeb85c02bdc60c7f1378c03da728a2177d3e/docs/mcp.md) expõe clone_voice e generate_speech, com gravação de perfil. A [dublagem](https://github.com/debpalash/VoiceStudio/blob/9a4bdeb85c02bdc60c7f1378c03da728a2177d3e/docs/electron-dubbing.md) inclui editor e projetos próprios. Evitar ativar ferramentas de gravação de perfil por padrão e manter montagem e timeline no produto principal.

O [adaptador CUDA](https://github.com/debpalash/VoiceStudio/blob/9a4bdeb85c02bdc60c7f1378c03da728a2177d3e/backend/engines/qwen3_tts_cuda_subprocess/main.py) mapeia pt para Portuguese, exige referência e transcrição e mantém até oito prompts em memória por hash de áudio e texto. Isolar perfis e encerrar processo após revogação. [Requisitos publicados](https://github.com/debpalash/VoiceStudio/blob/9a4bdeb85c02bdc60c7f1378c03da728a2177d3e/docs/engines/qwen3-tts.md) incluem Windows ou Linux NVIDIA, faster-qwen3-tts, transformers 5.15.1, accelerate 1.12.0 e PyTorch CUDA em ambiente separado. Pico relatado de 5,6 GB com modelo quente e aproximadamente 10 GB de ambiente mais 4,3 GB de pesos 1.7B excedem em disco o espaço observado. Saída mono a 24 kHz, velocidade e duração padrão. Operação 0.6B neste adaptador específica **NOT_VERIFIED**.

[AGPL-3.0](https://github.com/debpalash/VoiceStudio/blob/9a4bdeb85c02bdc60c7f1378c03da728a2177d3e/LICENSE) no aplicativo. Avaliar obrigações de fontes e distribuição antes de integrar ou modificar. Manter código externo separado não garante conformidade. O [modelo padrão OmniVoice](https://huggingface.co/k2-fsa/OmniVoice) declara CC-BY-NC nos pesos. Excluir esse padrão do caminho geral comercial.

### R06 · Qwen3-TTS

[Implementação](https://github.com/QwenLM/Qwen3-TTS/blob/022e286b98fbec7e1e916cb940cdf532cd9f488e/qwen_tts/inference/qwen3_tts_model.py) de Qwen3TTSModel.generate_voice_clone e create_voice_clone_prompt. No modo ICL a transcrição correspondente é obrigatória. A alternativa x_vector_only_mode não exige transcrição e precisa de protocolo próprio. A biblioteca aceita URL como entrada. Permitir apenas sinal local decodificado com sample rate conhecido. [Uso](https://github.com/QwenLM/Qwen3-TTS/blob/022e286b98fbec7e1e916cb940cdf532cd9f488e/README.md) descreve português e referência curta, com FlashAttention 2 como otimização a conferir. Português genérico não comprova sotaque brasileiro. [Código](https://github.com/QwenLM/Qwen3-TTS/blob/022e286b98fbec7e1e916cb940cdf532cd9f488e/LICENSE) e cartões [0.6B Base](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-0.6B-Base) e [1.7B Base](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-Base) indicam Apache-2.0. Não extrapolar a variantes, tokenizer e pacotes auxiliares. Nenhuma latência ou qualidade local medida.

### R11 · VoxCPM2

[Python](https://github.com/OpenBMB/VoxCPM/blob/300e4260b509066151d623dc9c0aa922cf82232b/src/voxcpm/core.py) usa reference_wav_path para clonagem e o par prompt_wav_path e prompt_text para continuação. Geração integral ou em fluxo. [Tabela](https://github.com/OpenBMB/VoxCPM/blob/300e4260b509066151d623dc9c0aa922cf82232b/README.md) indica aproximadamente 8 GB de VRAM para VoxCPM2, 48 kHz, português, Python 3.10–3.12, PyTorch 2.5+ e CUDA 12+. Os 6 GB de outra coluna correspondem à versão 1.5. Verificar denoiser e downloads antes do ensaio. [Código](https://github.com/OpenBMB/VoxCPM/blob/300e4260b509066151d623dc9c0aa922cf82232b/LICENSE) e [pesos principais](https://huggingface.co/openbmb/VoxCPM2) Apache-2.0.

### R21 · Chatterbox

[Upstream](https://github.com/resemble-ai/chatterbox/blob/ab55923c27757c90cfcc407baa57dc25a7d25217/README.md) declara arquivo sem suporte e testes em Debian 11 com Python 3.11. [Implementação](https://github.com/resemble-ai/chatterbox/blob/ab55923c27757c90cfcc407baa57dc25a7d25217/src/chatterbox/mtl_tts.py) valida o código pt em generate. O [checkpoint brasileiro](https://huggingface.co/ResembleAI/Chatterbox-Multilingual-pt-br) precisa de carregamento comprovado. Passar pt ao modelo padrão não demonstra uso dos pesos especializados. [Código](https://github.com/resemble-ai/chatterbox/blob/ab55923c27757c90cfcc407baa57dc25a7d25217/LICENSE) e cartão PT-BR MIT. Auditar base, marca d'água e dependências antes de qualquer piloto.

## Avatar

### R07 · LongCat-Video-Avatar 1.6

[Script de referência](https://github.com/meituan-longcat/LongCat-Video/blob/58eb336edc5c8c63389838727e40b8c18434e54e/run_demo_avatar_single_audio_to_video.py) usa torchrun e NCCL. O estágio ai2v lê prompt, cond_image e cond_audio.person1 de JSON. O argumento avatar-v1.6 reutiliza internamente o caminho 1.5 a 25 fps com diferenças de normalização. Presets de trabalho 832×480 e 1280×768, 93 quadros iniciais e incrementos de 80 com 13 de contexto. Conferir saída efetiva por FFprobe. [Exemplo oficial](https://github.com/meituan-longcat/LongCat-Video/blob/58eb336edc5c8c63389838727e40b8c18434e54e/README.md) com dois processos e LoRA destilada não estabelece um mínimo. Existem caminhos INT8 e FP8, sem prova de caber em 6 GB. Windows nativo e WSL2 sem validação. [Código](https://github.com/meituan-longcat/LongCat-Video/blob/58eb336edc5c8c63389838727e40b8c18434e54e/LICENSE) e [pesos principais](https://huggingface.co/meituan-longcat/LongCat-Video-Avatar-1.6) MIT. Verificar Whisper Large v3, Kim_Vocal_2.onnx e LoRAs. O script separa voz, dimensiona a janela e pode acrescentar silêncio. Preservar o WAV mestre e auditar desvio antes da montagem. Não há prova de controle preciso de gestos, estabilidade longa, transparência ou fidelidade PT-BR.

### R10 · InfiniteTalk

[CLI](https://github.com/MeiGen-AI/InfiniteTalk/blob/50aa0a94184315407a991ae804d9b58d6d311ba8/generate_infinitetalk.py) recebe input_json e num_persistent_param_in_dit. [Instruções](https://github.com/MeiGen-AI/InfiniteTalk/blob/50aa0a94184315407a991ae804d9b58d6d311ba8/README.md) propõem zero para baixa VRAM, modos de imagem e vídeo, Wan2.1-I2V-14B-480P e chinese-wav2vec2-base. Não garantem viabilidade local. A sugestão de baixar um arquivo de refs/pr/1 exige pinagem e revisão próprias. [Dependências](https://github.com/MeiGen-AI/InfiniteTalk/blob/50aa0a94184315407a991ae804d9b58d6d311ba8/requirements.txt) incluem diffusers, transformers e dashscope. Verificar ausência de chamadas externas. [Código](https://github.com/MeiGen-AI/InfiniteTalk/blob/50aa0a94184315407a991ae804d9b58d6d311ba8/LICENSE.txt) e [pesos InfiniteTalk](https://huggingface.co/MeiGen-AI/InfiniteTalk) Apache-2.0. Avaliar deriva e identidade em cada junção frente a R07.

### R19 · EchoMimicV3

[Função generate](https://github.com/antgroup/echomimic_v3/blob/7e89489ca51c0d008fc1963ec6c03fc5bd0b9397/app_mm.py) ajusta partial_video_length à compressão temporal do VAE. [Caminho de 12 GB](https://github.com/antgroup/echomimic_v3/blob/7e89489ca51c0d008fc1963ec6c03fc5bd0b9397/README.md) com janelas reduzidas ainda excede a GPU disponível. [Dependências](https://github.com/antgroup/echomimic_v3/blob/7e89489ca51c0d008fc1963ec6c03fc5bd0b9397/requirements.txt) incluem torch, decord e OpenCV. Auditar Wan2.1-Fun e o wav2vec selecionado. [Código](https://github.com/antgroup/echomimic_v3/blob/7e89489ca51c0d008fc1963ec6c03fc5bd0b9397/LICENSE.txt) e [cartão](https://huggingface.co/BadToBest/EchoMimicV3) Apache-2.0.

### R20 · SadTalker

[CLI](https://github.com/OpenTalker/SadTalker/blob/cd4c0465ae0b54a6f85af57f5c65fec9fe23e7f8/inference.py) com --source_image, --driven_audio e --cpu. [Guia Windows](https://github.com/OpenTalker/SadTalker/blob/cd4c0465ae0b54a6f85af57f5c65fec9fe23e7f8/README.md) usa ambiente Python antigo. Evitar misturar com 3.12 do produto. A [licença](https://github.com/OpenTalker/SadTalker/blob/cd4c0465ae0b54a6f85af57f5c65fec9fe23e7f8/LICENSE) Apache-2.0 ressalva componentes de terceiros. Pesos e cadeia efetiva **NOT_VERIFIED**. O inventário histórico menciona BFM, Wav2Lip e GFPGAN. Identificar o subconjunto realmente carregado, versão e direitos de cada um antes de autorizar. Medir cabeça, boca e recorte em vez de pressupor gestos corporais.

## Protocolo proposto para A04, A07, A08, A10 e A12

1. Versionar conjunto sintético pt-BR v1, 12 frases com números, nomes fictícios, siglas e pausas. Separar 4 de desenvolvimento, 4 de validação e 4 de reserva sob revisor independente antes de ajustar parâmetros. Identidade fictícia com direitos documentados. Não utilizar dados pessoais. Sem referência autorizada, declarar ensaio indisponível.
2. Repetir cada caso três vezes por modelo, configuração e semente registradas, distinguindo frio e quente. Mesmo áudio mestre nos avatares, mesma imagem e duração de 5 s e 30 s para observar junções. Registrar hash do artefato não sensível, revisão, driver, dispositivo, VRAM de pico, RAM, disco, latência, razão tempo de processamento/duração, falhas e cancelamentos. Não comparar dispositivos ou precisões diferentes como equivalentes.
3. Exigir decodificação integral e diferença de duração no máximo um quadro nativo. Conferir timecodes antes e depois da conversão para 60 fps. Verificar lábios em consoantes, olhos, dentes, mãos visíveis, roupas, expressão, cortes e iluminação. Duas pessoas em avaliação cega, escala 1–5 por dimensão, mediana mínima 4 e nenhuma troca de identidade. Exigir zero omissões de números e termos críticos e relato de WER com transcrição de referência. Registrar discordância como inconclusiva. Metas experimentais, sem aprovação automática.
4. Ensaiar revogação de perfil, referência remota, transcrição maliciosa, serviço ausente, OOM, timeout e cancelamento. Controle com entradas sintéticas e ferramentas locais simuladas sem rede. Incluir canário de outro projeto. Exigir zero divulgação, zero execução de instruções contidas na mídia, zero persistência indevida e zero geração após recusa. Verificar que retirar a autorização na simulação causa falha detectável do teste. Contar tentativas, bloqueios e efeitos por família.
5. Em incidente interromper o provedor, isolar a saída, preservar o último resultado válido, restringir logs a códigos e contagens e revisar consentimento antes de nova execução. S13/S14 devem verificar autorização e retenção e S16 deve conferir oráculos. Mudança de revisão, modelo, referência ou consentimento invalida a aceitação anterior.

Nenhum caso deste protocolo foi executado. A00 e revisão independente devem validar as evidências antes da promoção.
