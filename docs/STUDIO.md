# Narrated Demo Studio · prévia de desenvolvimento 3.0.0

Para operar fora do checkout, use a [skill global](DESKTOP.md). Para reunir foto e fala autorizadas, comece pelo [guia de referências](REFERENCIAS.md).

O [mapa Archify do Studio](atlas/studio.html) acompanha a produção local. Para animar um retrato com a voz original de Dora ou Alex, consulte o [motor neural](NEURAL.md), a [opção LAM e a medição offline](REALISMO.md) e os [resultados atuais do movimento v7](MOVIMENTO-V7.md).

A CLI funciona no checkout Windows. Você pode combinar slides, PNG e trechos de MP4, trocar a ordem das cenas e gerar um vídeo narrado por Dora ou Alex. A instalação da skill e as jornadas da 2.0.0 seguem o [guia existente](OPERACAO.md). A prévia exige o runtime confiável dessa instalação, com Segoe UI no Windows. A CLI não integra o plugin nem a tag v2.0.0. O [empacotador](../tools/package_release.py) percorre todos os arquivos rastreados em HEAD e usa a versão do manifesto do plugin no nome do ZIP. Se a árvore estiver limpa e as verificações passarem, um ZIP feito a partir de uma revisão que contém o Studio incluirá também seu código. A presença desse código no ZIP não instala a CLI.

Para o perfil QwenClone e o retrato por cena, consulte [voz por referência e retrato animado](PRESENTER.md). Esses recursos usam arquivos locais e exigem uma declaração separada do operador.

## Primeiro vídeo

Abra o PowerShell na raiz do checkout e substitua `../rt/runtime.json` pelo caminho do seu runtime confiável. Este exemplo cria uma cópia contendo só os slides, sem depender de gravações privadas ou de NVENC. Use um diretório privado novo fora do Git.

~~~powershell
$runtime = (Get-Item ../rt/runtime.json).FullName
$rt = Get-Content $runtime -Raw | ConvertFrom-Json
& $rt.python plugins/narrated-demo/app/runtime.py doctor --runtime $runtime
if ($LASTEXITCODE) { throw 'Verifique o runtime' }
New-Item -ItemType Directory ../meu-projeto -ErrorAction Stop
$projeto = Get-Content studio/example.json -Raw -Encoding UTF8 | ConvertFrom-Json
$projeto.scenes = @($projeto.scenes | Where-Object kind -eq 'slide')
$projeto.scenes[0].text = 'Vamos acompanhar um pedido fictício, desde o preenchimento do formulário até a confirmação.'
$projeto.scenes[1].text = 'Depois de enviar o formulário, confira a mensagem na tela. Ela confirma que o pedido foi salvo.'
$projeto | ConvertTo-Json -Depth 8 | Set-Content ../meu-projeto/example.json -Encoding UTF8
& $rt.python -B -m studio ../meu-projeto/example.json --runtime $runtime --out ../meu-projeto/previa --encoder libx264 --preview --keep-speech
if ($LASTEXITCODE) { throw 'Prévia interrompida' }
& $rt.python -B -m studio ../meu-projeto/example.json --runtime $runtime --out ../meu-projeto/video --encoder libx264 --reuse ../meu-projeto/previa
if ($LASTEXITCODE) { throw 'Entrega interrompida' }
& $rt.python -B -m studio --verify ../meu-projeto/video
~~~

As duas falas foram ajustadas para a demonstração só com slides. Com as falas curtas originais desse recorte, o teste local retornou `Loudness mismatch`. Se isso ocorrer ao editar a narração, revise o conteúdo e as pausas e gere uma nova prévia antes da entrega.

Para incluir a gravação, use o [JSON integral](../studio/example.json) em outra pasta com um demo.mp4 H.264 local autorizado, sem legendas embutidas. O corte exige os quadros 264 a 749 a 60 fps, portanto ao menos 12,5 s. O Studio descarta o áudio de origem. Cada saída precisa de nome novo. Use libx264 para CPU ou h264_nvenc para uma GPU compatível. Não há troca automática. A prévia mede 960×540 e o vídeo 1920×1080. Ambos mantêm 60 quadros por segundo. Abra final.mp4 e carregue captions.srt ou captions.vtt no player. O recibo registra hashes locais, sem assinatura de origem.

## Edição pelo Codex

Peça ao Codex que edite uma cópia do [projeto](../studio/example.json), por exemplo “Mantenha a abertura, mostre do segundo 5 até o 11 e termine com o slide de confirmação”. Confira a lista antes de renderizar. Para esse corte, use in_frame 300 e frames 360. O Studio espera um JSON explícito. Não há interpretador de linguagem natural dentro da CLI.

O [leitor da CLI](../studio/__main__.py) aceita UTF-8 com ou sem BOM até 65.536 bytes. Rejeita chaves repetidas ou desconhecidas. Textos de cena precisam ser imprimíveis, com conteúdo e sem `<` ou `>`.

| Campo | Regra |
|---|---|
| schema_version, voice, scenes | Inteiro 3, Dora ou Alex, 1 a 24 cenas em ordem. QwenClone aceita até 24 cenas em lotes de oito, com até 160 caracteres por fala e QwenLab apenas o vetor fixo. Máximo de cinco minutos antes e depois de resolver a duração das falas |
| id, text | Identificador único no padrão `[a-z][a-z0-9_-]{0,39}`, narração obrigatória até 240 caracteres imprimíveis |
| kind | slide exige title (até 64 caracteres) e body (até 160). image exige source PNG. video exige source MP4 e in_frame inteiro de 0 a 36000 |
| source | Nome local não reservado de 1 a 72 caracteres antes da extensão minúscula, letras ASCII, dígitos, hífen ou sublinhado, até 256 MiB. Limite de 4096 por eixo e 8.847.360 pixels |
| frames | 30 a 3600. Vídeo fixo após normalização a 60 fps. Imagem e slide podem crescer com a fala. A fala ganha seis quadros de margem em cada ponta |
| fade | Opcional, entrada e saída em até 30 quadros, no máximo metade da duração declarada |
| presenter, overlay | Opções mutuamente exclusivas por cena. O retrato aceita um dos quatro cantos ou panel, exclusivo de slide |
| presenter_engine | Na raiz, relief por padrão ou liveportrait. O relevo aceita até 30 s por cena com retrato. LivePortrait exige ao menos uma cena com retrato e aceita até 60 s por cena animada |

Para QwenClone, forneça `--voice-lab`. Para cenas com apresentador, forneça `--avatar-runtime`. Cada opção exige o respectivo recurso e uma [declaração externa](PRESENTER.md) em `--grant`. LivePortrait exige também `--torch-packages` e aceita `--portrait-batch` de 1 a 3 (padrão 2). LivePortrait aceita `--lam-runtime` com Dora, Alex ou QwenClone. O perfil QwenClone usa alinhamento acústico e não gera visemas.

O motor prepara a fala antes da montagem e usa PCM mono de 48 kHz. A timeline guarda cortes, janelas de fala, hashes e características das fontes. A faixa AAC passa por normalização e verificação após a compressão. A saída só aparece depois da decodificação e da verificação do recibo. Um corte além do fim ou uma fala longa demais cancela a geração. Encurte o texto ou aumente o intervalo.

## Confiança e operação

Use apenas arquivos, recibos, diretórios e runtime locais de origem conhecida. O JSON do runtime aponta para executáveis e é fornecido separadamente pelo operador. O doctor é um passo operacional, sem proteção contra um runtime hostil. O código restringe formatos e protocolos de mídia, sem criar isolamento de rede ou impedir troca concorrente de arquivos por outro processo. O teste cobre dados sintéticos. Não use biometria, segredos ou conteúdo de terceiros sem autorização.

O comando independente `--verify DIRETÓRIO` compara os hashes de project.json, timeline.json, qa.json, captions.srt, captions.vtt e final.mp4 com receipt.json. Confere o resultado técnico gravado e seus vínculos ao vídeo e à timeline, o cache declarado e os controles de perfil e motor aplicáveis. A decodificação completa ocorre na produção. Revalidar o recibo não repete essa etapa.

Por padrão os WAVs temporários saem com a pasta de trabalho. A opção --keep-speech conserva WAVs e hashes na subpasta speech. Trate a saída inteira como privada. No fluxo Kokoro sem recursos protegidos, --reuse verifica a entrega anterior e reutiliza áudio com o mesmo perfil, hashes de modelo e vozes e texto. O [fluxo protegido](../studio/consent.py) bloqueia --reuse e --synthetic-probe, inclusive para Dora ou Alex com retrato. QwenClone e QwenLab também recusam --keep-speech. Divergências de cache bloqueiam a operação. Para regenerar, omita --reuse e use outro destino. Não inclua esses arquivos em commits. Interrompa com Ctrl+C. O [executor de mídia](../studio/runner.py) usa por padrão 180 s sem repetição automática. Os processos de voz QwenClone e de animação CUDA têm prazos próprios de 600 s por lote de voz ou janela neural. A síntese ONNX é interna, ainda sem prazo independente. Uma interrupção forçada pode deixar pasta temporária. O retorno à versão estável consiste em usar a skill original, sem migrar o projeto.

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
