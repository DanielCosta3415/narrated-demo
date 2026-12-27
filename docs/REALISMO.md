# Studio 3.1.0 · Realismo facial e produção prolongada

> Na versão 3.1.0, consulte o [guia da Fase A](MOVIMENTO-V8.md) para usar o movimento v8, o painel P01 e a montagem de capítulos.

O módulo experimental de LivePortrait para GPU no Studio 3.1.0 usa o [movimento v8](MOVIMENTO-V8.md), com [microexpressões da v6](MOVIMENTO-V6.md) e calibração labial por perfil. Consulte os mapas Archify de [uso da GPU](atlas/gpu.html) e [qualidade](atlas/qualidade.html). Para conferir os discursos de três e cinco minutos, veja o [protocolo dos ensaios longos](ENSAIOS-LONGOS.md).

## Histórico dos marcos 18 a 26

A tabela registra o estágio de 26 de dezembro de 2026. A medição curta e a produção de 78,533 s abaixo correspondem ao movimento v3. A partir da v6, a ênfase passou a usar a intensidade da fala.

| Marco | Implementação e evidência |
|---|---|
| M18 | [Movimento facial](../studio/portrait_worker.py) desloca os pontos latentes 20 e 17 em profundidades opostas, sem exigir abertura maior. A força desaparece no fechamento. Foram medidos 20 ajustes por retrato sintético. |
| M19 | Olhos, sobrancelhas, bochechas e orientação da cabeça recebem pequenas variações. O [controle de ênfase](../studio/neural.py) seleciona picos espaçados da articulação. É uma heurística de animação, sem inferência de estados mentais. |
| M20 | Piscadas com semente por perfil, intervalos variáveis e relógio absoluto. O teste de 60 s compara a sequência com a anterior deslocada em 16 s e recomeça de um ponto intermediário para verificar determinismo. |
| M21 | [Face Landmarker](../tools/face_qa.py) mede o retrato decodificado no painel ou canto em cada pose. Armazena estatísticas por corte, por classe e globais, sem trilha bruta de pontos. |
| M22 | [Driver ONNX](../studio/lam.py) do LAM Audio2Expression na CPU. O sinal do Kokoro é reamostrado separadamente para 16 kHz. Janelas de oito segundos com contexto de um segundo por lado. O áudio original não recebe processamento do LAM. |
| M23 | [Ensaio NVIDIA Claire](A2F.md) em dois áudios compartilhados com o LAM. Comparação numérica de resposta, sem gerar vídeo por uma malha NVIDIA. |
| M24 | Até 3.600 quadros por cena neural a 60 fps. Janelas de até 1.800 poses a 30 Hz por execução, com verificação da autorização antes de cada janela. O limite do projeto permanece em 18.000 quadros, até 24 cenas. |
| M25 | O LivePortrait processa lotes de uma a três poses com FP16 na rede de deformação e no decodificador. Reutiliza características da foto por janela. O FFmpeg recebe NVENC quando escolhido pelo operador. |
| M26 | Dois comparativos lado a lado, análise das bocas, verificação dos recibos e medições antes e depois. A preferência subjetiva do público continua em aberto. |

## Como reproduzir

Execute na raiz do código completo para Windows. Os ambientes de LivePortrait, LAM e MediaPipe são opcionais e preparados separadamente do núcleo Kokoro. Usar somente diretórios privados locais, com o runtime aprovado, [ambiente LivePortrait](NEURAL.md) e [autorização de foto](PRESENTER.md) válida e vinculada ao projeto e aos arquivos. Não inserir referência de voz nos perfis Dora e Alex. As declarações temporárias do laboratório expiram. Não habilitar automaticamente rede, credenciais ou download durante uma produção.

O laboratório já tinha os ambientes provisionados. O bloco de preparação abaixo usa rede para downloads e instalação via pip. Execute-o apenas se houver autorização para obter essas dependências. Para uma nova instalação, preparar primeiro os ativos opcionais com os comandos abaixo em destinos inéditos. A opção --source permite copiar de um espelho local em vez de --download. Os downloads desta rodada foram conferidos pelos mesmos hashes. O novo utilitário teve o caminho de cópia local ensaiado. Uma instalação integral do zero permanece sem qualificação.

~~~powershell
$r = Get-Content ../rt/runtime.json -Raw | ConvertFrom-Json
& $r.python -B -m tools.prepare_motion lam --download --out ../lam7
if ($LASTEXITCODE) { throw 'Falha ao preparar LAM' }
& $r.python -B -m tools.prepare_motion mediapipe --download --out ../mp7
if ($LASTEXITCODE) { throw 'Falha ao preparar MediaPipe' }
& $r.python -B -m venv ../mp7/venv
if ($LASTEXITCODE) { throw 'Falha ao criar ambiente' }
& ../mp7/venv/Scripts/python.exe -B -m pip install --only-binary=:all: mediapipe==0.10.32 numpy==2.2.6 pillow==11.3.0
if ($LASTEXITCODE) { throw 'Falha ao instalar pacotes' }
& ../mp7/venv/Scripts/python.exe -B -m pip check
~~~

Para uma nova produção com os ambientes existentes, selecionar Dora ou Alex. A análise é uma segunda etapa explícita. O relatório fica fora da pasta de entrega para preservar o recibo. Os [roteiros de slides](../experiments/long) estão no checkout. Substitua os caminhos privados dos ambientes e das permissões. Vincule a autorização aos bytes exatos do roteiro escolhido, com photo e sem voice ou assets.

~~~powershell
$r = Get-Content ../rt/runtime.json -Raw | ConvertFrom-Json
$v = 'Dora'
$out = "../ensaio-$v-$(New-Guid)"
& $r.python -B -m studio "experiments/long/$v.json" --runtime ../rt/runtime.json --out $out --encoder h264_nvenc --grant "../permissoes/$v.json" --avatar-runtime ../portrait-runtime5 --torch-packages ../voice-lab3/venv/Lib/site-packages --portrait-batch 2 --lam-runtime ../lam7
if ($LASTEXITCODE) { throw 'Produção interrompida' }
& $r.python -B -m studio --verify $out
if ($LASTEXITCODE) { throw 'Recibo inválido' }
& ../mp7/venv/Scripts/python.exe -B tools/face_qa.py --video-dir $out --out "$out-face.json" --model ../mp7/face_landmarker.task --ffmpeg $r.ffmpeg
if ($LASTEXITCODE) { throw 'Falha na medição facial' }
~~~

Sem --lam-runtime, Dora e Alex conservam os visemas do Kokoro e QwenClone usa o sinal da fala. Com LAM e LivePortrait, QwenClone segue o [alinhamento acústico](REFERENCIAS.md). QwenLab e relevo não aceitam LAM. A falha de um motor solicitado interrompe a produção. O operador pode selecionar --portrait-batch 1 com menos memória disponível. Não há ajuste silencioso de motor ou voz. O ensaio histórico de 78,533 s usou outro roteiro local. Para exigir detecção em todas as poses, acrescente --require-all à chamada de face_qa.py. A aprovação da cobertura não comprova naturalidade.

## Evidência curta e interpretação

A coluna inicial usa os vídeos do checkpoint 17 em ../show6. A final utiliza ../show7/Dora e ../show7/Alex, movimento v3 e LAM. O analisador trabalha em imagens independentes, considera fades e usa uma observação por pose. Os relatórios estão em ../mp7/show6-*.json e ../mp7/show7-*.json.

| Medida | Dora antes | Dora final | Alex antes | Alex final |
|---|---:|---:|---:|---:|
| Poses detectadas | 417/419 | 417/419 | 418/420 | 418/420 |
| Largura labial normalizada em round | 0,5773 | 0,5353 | 0,5745 | 0,5095 |
| mouthPucker médio em round | 0,0108 | 0,1092 | 0,0017 | 0,2809 |
| Abertura média em closed | 0,0006 | 0,0010 | 0,0020 | 0,0016 |
| Abertura média em open | 0,1071 | 0,1012 | 0,0948 | 0,0950 |

A largura usa a distância entre os cantos da boca dividida pela distância entre os cantos externos dos olhos. A redução de cerca de 7,3% e 11,3% em round é coerente com o efeito desejado. As medidas do MediaPipe são aproximações em imagens. Não estabelecem profundidade em milímetros nem uma preferência humana. A variante intermediária NativeDora sem LAM e com a primeira calibração aumentou a largura em round para 0,5917. A varredura de parâmetros orientou a correção. A calibração e a mistura com LAM mudaram juntas. O ganho isolado do LAM não foi estabelecido.

A amostra contém apenas nove eventos de fechamento por voz. A mediana de pixels claros na região das bilabiais permaneceu em zero. O contraste de dentes entre classes caiu de 3,20 para 2,38 pontos percentuais na Dora e de 0,44 para 0,01 no Alex. Os recortes em ../show7/qa mostram lábios fechados nas bilabiais e abertos nas vogais. Medir distância labial complementa esse limiar de brilho, muito sensível à iluminação e ao personagem.

O perfil Kokoro é pf_dora ou pm_alex, pt-br, velocidade 1 e sem alteração de pausas. Os textos, tempos e quantidades de amostras coincidem com a base. A síntese regenerada não é idêntica byte a byte. Correlação do PCM final com o checkpoint 17 de 0,9945 e 0,9932. Cada comparativo usa uma única trilha, cujo PCM foi conferido contra a saída nova. O painel esquerdo mostra a imagem anterior. Os comparativos têm 1.024 × 578. As entregas finais permanecem em 1.920 × 1.080 a 60 fps, com rosto de 512 × 512 a 30 fps.

| Medida final | Dora | Alex |
|---|---:|---:|
| Quadros finais | 836 | 839 |
| Tempo da etapa de avatar | 63,59 s | 75,80 s |
| Pico alocado pelo PyTorch | 1.616,32 MiB | 1.617,82 MiB |
| Pico reservado pelo PyTorch | 1.994 MiB | 1.994 MiB |
| LUFS integrados | −16,58 | −16,60 |

A máquina executou outras tarefas durante parte das medições. O lote de dois é uma escolha conservadora. O lote de três consumiu mais memória no teste longo. Não há evidência de ganho consistente de velocidade sobre o checkpoint 17. O benefício comprovável é o limite de 1.350 MiB para RGB temporário por janela, independentemente da duração total. O modelo é recarregado por janela e cada cena é integralmente codificada antes da remoção do diretório temporário. Não há retomada de janela após encerramento abrupto.

## Dependências e limites

- [LivePortrait](https://github.com/KlingAIResearch/LivePortrait/blob/main/LICENSE) e seu subconjunto fixado permanecem sem modelos InsightFace. Os pontos são latentes e dependem do retrato.
- O [LAM original](https://github.com/aigc3d/LAM_Audio2Expression), seus [pesos](https://huggingface.co/3DAIGC/LAM_audio2exp) e a [conversão ONNX usada](https://huggingface.co/myned-ai/wav2arkit_cpu/tree/48b7d27a147d4dfcce4c8225b11209ce4cd76e05) indicam Apache 2.0. O grafo e os dados externos são verificados antes da abertura. A pasta deve permanecer sob controle do operador para impedir troca posterior. Não foi reproduzida a conversão de terceiros.
- [MediaPipe](https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker) e [modelo](https://huggingface.co/litert-community/MediaPipe-FaceLandmarker) em processo separado. O LAM lê os canais 24, 31 e 37 da conversão. MediaPipe procura os nomes dos controles, pois os índices não coincidem. O ambiente das bibliotecas nativas não é uma sandbox do sistema operacional.
- A análise não usou dados pessoais, uploads ou serviços pagos. Os pesos NVIDIA não fazem parte do núcleo ou da entrega. O pacote e a distribuição comercial exigem avaliação própria. Essas observações se referem ao ensaio local com Claire.

## Validação do discurso longo e da entrega local

A produção final ../show7/StudioDora usou o controlador v3 com LAM nos oito cortes e duas janelas. Foram 78,533 s, 4.712 quadros 1080p60 e 2.358 poses com detecção facial em todas as poses. A diferença de duas poses em relação a 4.712 ÷ 2 decorre do arredondamento por cena. A segunda janela inicia no quadro 3.519, aos 58,65 s. Conferimos visualmente a passagem, inclusive uma piscada na abertura do sétimo slide. O processo carregou de novo a foto e o modelo, mantendo o tempo global.

Na RTX 4050 Laptop, a produção completa levou cerca de 442 s. A etapa de avatar demorou 317,36 s, com pico alocado de 1.618,07 MiB e reservado de 1.994 MiB pelo PyTorch. O tempo inclui concorrência com outros testes e variações do sistema. O controle ../show7/LongDora com movimento v2 e lote de três não usou LAM. Naquele checkpoint a qualificação de três ou cinco minutos em hardware real estava pendente. Há testes de particionamento para cinco minutos e limite explícito de 600 s por execução do processo CUDA.

### Rastreabilidade

- ../show7/index.html contém a revisão local. O teste Playwright offline em ../show7/review.cjs abriu os três vídeos, validou as durações, alternou os controles e aplicou meia velocidade. A largura móvel de 390 px não apresentou rolagem horizontal.
- ../show7/tests.log registra 90 testes aprovados. Os cinco arquivos ../studio7-base-test_*.log somam 39 casos. ../studio7-base-voices.log registra os dois testes curtos de captura e retomada. O diagnóstico do runtime e o pip check do ambiente de medição passaram.
- Os relatórios ../mp7/show7-StudioDora.json, ../mp7/show7-Dora.json e ../mp7/show7-Alex.json contêm hashes dos vídeos e das linhas do tempo. Os diretórios de entrega contêm o projeto, a linha do tempo, o recibo, QA, SRT, VTT e MP4.
- A00 integrou a animação e a execução. S08 produziu o adaptador do LAM, S16 a medição facial e S26 o pré-voo NVIDIA. G01 reconferiu 18 hashes referentes aos dois vídeos curtos e ao controle longo. A revisão motivou a proteção contra leituras bloqueadas, a verificação de caminhos locais, a conferência das revisões LAM e a calibração. A00 validou a versão longa definitiva separadamente. O teste de formato do recibo não autentica a autoria local.

SHA-256 dos MP4 finais

- Dora `567336820f5d5e6493097f171ff0579baedf1b88218d21049c380c18222631fa`
- Alex `eac18426cb98ea95f5d7d1eda72c8c3a562b8484adb73ad94815222b907300ef`
- Tutorial longo `023b3fec60aac35800f1d16913811357f76bcc0b3fa231bf82002cf50c409945`
