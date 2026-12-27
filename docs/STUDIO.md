# Narrated Demo Studio · prévia de desenvolvimento 3.0.0

Consulte os [ensaios de três e cinco minutos com movimento v4](ENSAIOS-LONGOS.md).

Para o motor LivePortrait com LAM, janelas de renderização e medição facial offline, consulte [produção prolongada](REALISMO.md).

Veja como [usar o LivePortrait com as vozes originais](NEURAL.md) na RTX 4050.

A CLI funciona no checkout Windows. Você pode combinar slides, PNG e trechos de MP4, trocar a ordem das cenas e gerar um vídeo narrado por Dora ou Alex. A instalação da skill e as jornadas da 2.0.0 seguem o [guia existente](OPERACAO.md). A prévia exige o runtime confiável dessa instalação, com Segoe UI no Windows. A CLI ainda fica fora do pacote.

Para o perfil QwenClone e o retrato por cena, consulte [voz por referência e retrato animado](PRESENTER.md). A interface usa arquivos locais e exige uma declaração separada do operador.

## Primeiro vídeo

Abra o PowerShell na raiz do checkout. Use uma pasta de trabalho privada fora do repositório. O exemplo espera um MP4 local H.264 com pelo menos 12,5 segundos na mesma pasta do JSON. Use uma gravação fictícia sem legendas gravadas na imagem. O som da fonte é descartado. Neste exemplo a fonte é a composição antes das legendas do teste local da v2.

~~~powershell
$runtime = (Get-Item ../rt/runtime.json).FullName
$rt = Get-Content $runtime -Raw | ConvertFrom-Json
& $rt.python plugins/narrated-demo/app/runtime.py doctor --runtime $runtime
if ($LASTEXITCODE) { throw 'Verifique o runtime' }
New-Item -ItemType Directory ../meu-projeto -ErrorAction Stop
Copy-Item studio/example.json ../meu-projeto
Copy-Item ../baseline3-voices/Dora/work/master.mp4 ../meu-projeto/demo.mp4
& $rt.python -B -m studio ../meu-projeto/example.json --runtime $runtime --out ../meu-projeto/previa --encoder libx264 --preview --keep-speech
& $rt.python -B -m studio ../meu-projeto/example.json --runtime $runtime --out ../meu-projeto/video --encoder h264_nvenc --reuse ../meu-projeto/previa
& $rt.python -B -m studio --verify ../meu-projeto/video
~~~

Os caminhos de runtime e gravação exemplificam o laboratório local. Para testar somente os slides, remova o segundo objeto da lista e dispense a cópia do MP4. Cada saída precisa de nome novo. Use libx264 para CPU ou h264_nvenc para uma GPU compatível. Não há troca automática. A prévia mede 960×540 e o vídeo 1920×1080. Ambos mantêm 60 quadros por segundo. Abra final.mp4 e carregue captions.srt ou captions.vtt no player. O recibo registra hashes locais, sem assinatura de origem.

## Edição pelo Codex

Peça ao Codex que edite uma cópia do [projeto](../studio/example.json), por exemplo “Mantenha a abertura, mostre do segundo 5 até o 11 e termine com o slide de confirmação”. Confira a lista antes de renderizar. Para esse corte, use in_frame 300 e frames 360. O Studio espera um JSON explícito. Não há interpretador de linguagem natural dentro da CLI.

| Campo | Regra |
|---|---|
| schema_version, voice, scenes | Inteiro 3, Dora ou Alex, 1 a 24 cenas em ordem. QwenClone aceita até 8 cenas e QwenLab apenas o vetor fixo. Máximo de cinco minutos após resolução |
| id, text | Identificador único começando por letra minúscula, narração obrigatória até 240 caracteres imprimíveis |
| kind | slide exige title e body. image exige source PNG. video exige source MP4 e in_frame inteiro de 0 a 36000 |
| source | Nome simples no diretório do projeto, extensão minúscula, letras ASCII, dígitos, hífen ou sublinhado, até 256 MiB. Limite de 4096 por eixo e 8.847.360 pixels |
| frames | 30 a 3600. Vídeo fixo após normalização a 60 fps. Imagem e slide podem crescer com a fala. A fala ganha seis quadros de margem em cada ponta |
| fade | Opcional, entrada e saída em até 30 quadros, no máximo metade da cena |

O motor prepara a fala antes da montagem e usa PCM mono de 48 kHz. A timeline guarda cortes, janelas de fala, hashes e características das fontes. A faixa AAC passa por normalização e verificação após a compressão. A saída só aparece depois da decodificação e da verificação do recibo. Um corte além do fim ou uma fala longa demais cancela a geração. Encurte o texto ou aumente o intervalo.

## Confiança e operação

Use apenas arquivos, recibos, diretórios e runtime locais de origem conhecida. O JSON do runtime aponta para executáveis e é fornecido separadamente pelo operador. O doctor é um passo operacional, sem proteção contra um runtime hostil. O código restringe formatos e protocolos de mídia, sem criar isolamento de rede ou impedir troca concorrente de arquivos por outro processo. O teste cobre dados sintéticos. Não use biometria, segredos ou conteúdo de terceiros sem autorização.

Por padrão os WAVs temporários saem com a pasta de trabalho. A opção --keep-speech conserva WAVs e hashes na subpasta speech. Trate a saída inteira como privada. --reuse verifica a entrega anterior e reutiliza áudio com o mesmo perfil, hashes de modelo e vozes e texto. Cache adulterado bloqueia a operação. Para regenerar, omita --reuse e use outro destino. Não inclua esses arquivos em commits. Interrompa com Ctrl+C. Cada processo de mídia tem prazo de 180 s sem repetição automática. A síntese ONNX é interna, ainda sem prazo independente. Uma interrupção forçada pode deixar pasta temporária. O retorno à versão estável consiste em usar a skill original, sem migrar o projeto.

## Verificação e evolução

~~~powershell
$env:NARRATED_DEMO_RUNTIME = $runtime
& $rt.python -B -m unittest discover -s tests -p 'test_*3.py' -v
& $rt.python tools/check_research.py
& $rt.python tools/check_docs.py
~~~

Sem runtime explícito, os testes de mídia que precisam de binários são pulados. Consulte os [resultados](STUDIO-RESULTADOS.md), os [requisitos](architecture/REQUIREMENTS.md), as [decisões](architecture/STUDIO.md), a [matriz de componentes](research/REPOSITORY-INVENTORY.md) e os estudos de [núcleo e governança](research/CORE.md), [voz](research/VOICE.md), [avatar](research/AVATAR.md) e [edição](research/EDITING.md).

## Um segundo vídeo no canto da cena

Para destacar um detalhe da captura, adicione o objeto opcional abaixo dentro da cena de vídeo do exemplo. Coloque o segundo MP4 H.264 ao lado do projeto. A sobreposição mantém as proporções, ocupa uma caixa de até 30% por eixo e fica a cerca de 3% das bordas. Escolha top-left, top-right, bottom-left ou bottom-right. A posição é fixa durante a cena. O áudio da segunda fonte é descartado e o clipe precisa cobrir todos os quadros solicitados a partir de in_frame.

~~~json
{"overlay":{"source":"zoom.mp4","corner":"top-right","in_frame":264}}
~~~

O ensaio usou o mesmo vídeo do formulário recortado em 540×248 com origem no pixel (168,290), antes de aplicar o corte temporal às duas trilhas. Para outras capturas, escolha uma região apropriada. O recurso não gera um apresentador nem sincroniza lábios.

## Demonstração sintética em laboratório

Há um [experimento separado com Qwen3-TTS](../experiments/voice/README.md). O perfil QwenLab importa apenas o WAV de teste já conferido, exige uma cena com o texto exato e recusa o cache de Kokoro. O processo do Studio não importa o PyTorch. O exemplo pressupõe demo.mp4 e zoom.mp4 do ensaio de sobreposição. O parâmetro --synthetic-probe não dá acesso a perfis de pessoas.

~~~powershell
Copy-Item experiments/voice/example.json ../studio-showcase/nova-amostra.json
& $rt.python -B -m studio ../studio-showcase/nova-amostra.json --runtime $runtime --out ../studio-showcase/nova-saida --encoder h264_nvenc --synthetic-probe ../voice-lab3/probe.wav
~~~

Se o hash divergir, a geração recusa a nova referência. Não substitua o hash por um valor vindo do projeto. Novas amostras exigem autorização e revisão de procedência independentes.
