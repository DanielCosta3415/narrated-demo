# Narrated Demo Studio 3.1.0 · preparar voz e retrato

> Na versão 3.1.0, consulte o [guia da Fase A](MOVIMENTO-V8.md) para usar o movimento v8, o painel P01 e a montagem de capítulos.

Para narrar com Dora ou Alex sem retrato, siga o [guia da CLI com Kokoro](STUDIO.md). O fluxo abaixo usa os laboratórios opcionais de voz e imagem. Para o exemplo completo, prepare os ambientes separadamente e confira se o comando `info` da skill global indica `extended`. A execução depende de MediaPipe para a foto, CUDA para QwenClone e LivePortrait, LAM para a animação escolhida e NVENC para a codificação padrão.

Este guia usa a [skill global no Windows](DESKTOP.md). Comece com insumos fictícios. Para material de uma pessoa, só prossiga com autorização específica para o tratamento pretendido. A clonagem e os retratos animados são experimentais. Guarde entradas, perfis e declarações em pastas privadas fora do Git. O preparo cria cópias. A revogação impede novos usos detectados pelo motor, sem apagar cópias ou vídeos anteriores.

## Qual caminho escolher?

| Resultado | Projeto | Referências | Opções em `studio` |
|---|---|---|---|
| Narração original | Dora ou Alex | Nenhuma sem retrato | Sem opções de identidade |
| Retrato com voz original | Dora ou Alex e cenas com presenter | Foto | `--avatar liveportrait --lam --grant ARQUIVO` |
| Voz por referência | QwenClone | Voz | `--clone --grant ARQUIVO` |
| Apresentador com voz por referência | QwenClone e cenas com presenter | Foto e voz | `--clone --avatar liveportrait --lam --grant ARQUIVO` |
| Retrato em relevo | Cenas com presenter, motor relief | Foto e também voz se QwenClone | `--avatar relief --grant ARQUIVO`, somar `--clone` se aplicável |

Para LivePortrait defina `presenter_engine` como `liveportrait` na raiz do projeto. Com Dora e Alex o alinhamento usa visemas do Kokoro. Com QwenClone e LAM o modo padrão usa a fala gerada, sem tempos fonéticos. O modo opcional da Fase A estima visemas por alinhamento temporal. Em ambos os casos LAM é opcional. As opções de lançamento devem corresponder ao projeto. O comando de pré-verificação confere os insumos e a declaração. A execução confere também motores, espaço, duração real das falas e opções.

## Exemplo reproduzível com referências próprias autorizadas

Em uma pasta privada nova, coloque `foto.jpg`, `fala.wav` e `fala.txt`. O texto deve transcrever a referência, não o roteiro de saída. Abra o PowerShell nessa pasta. Cada saída precisa estar livre. O exemplo usa as duas referências e mostra como criar um rascunho que **não permite renderizar**.

~~~powershell
$nd = "$HOME/.agents/skills/narrated-demo/run.py"
$info = python -I -B $nd info | ConvertFrom-Json
if ($LASTEXITCODE -or $info.mode -ne 'extended') { throw 'Confira a instalação dos laboratórios' }
python -I -B $nd doctor
if ($LASTEXITCODE) { throw 'Revise o diagnóstico dos ambientes' }
python -I -B $nd prepare-photo foto.jpg --out foto
if ($LASTEXITCODE) { throw 'Revise a foto' }
python -I -B $nd prepare-voice fala.wav --transcript fala.txt --out voz
if ($LASTEXITCODE) { throw 'Revise a gravação' }
New-Item -ItemType Directory projeto -ErrorAction Stop
$p = Get-Content "$($info.root)/studio/example.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$p.voice = 'QwenClone'
$p | Add-Member -NotePropertyName presenter_engine -NotePropertyValue liveportrait
$p.scenes = @($p.scenes | Where-Object kind -eq 'slide')
foreach ($cena in $p.scenes) {
    $cena | Add-Member -NotePropertyName presenter -NotePropertyValue panel
}
$p | ConvertTo-Json -Depth 8 | Set-Content projeto/video.json -Encoding UTF8
python -I -B $nd draft projeto/video.json --photo foto/photo.json --voice voz/voice.json --out privado
if ($LASTEXITCODE) { throw 'Revise o projeto e os perfis' }
~~~

- **Foto.** O [preparador](../tools/prepare_photo.py) aceita JPEG ou PNG de uma imagem, até 16 MiB e 16 milhões de pixels, de 256 a 8192 pixels por eixo. Corrige a orientação EXIF, exige uma detecção de rosto e calcula o enquadramento, os olhos e a boca. Se a imagem ficar muito fechada, use `--framing wide` em outra pasta para ampliar a área selecionada em até 35%, limitada pela foto. Confira o PNG quadrado e a posição dos pontos. Use uma foto frontal com iluminação uniforme e boca em repouso. [Mapa do retrato](atlas/foto.html).
- **Áudio.** O [preparador](../studio/voice_reference.py) lê WAV PCM16 mono ou estéreo de 16 a 48 kHz, até 32 MiB. Para recortar use, por exemplo, `--start-ms 2000 --end-ms 9000` e transcreva apenas esse trecho. O intervalo precisa ter 3 a 15 s. O programa converte para mono, preserva a taxa e descarta metadados. Recusa saturação em pelo menos 0,1% das amostras de um canal, RMS sem componente contínua abaixo de −45 dBFS ou menos de 20% de janelas ativas de 20 ms. Confira `quality.json` e ouça o WAV. Esses indicadores não avaliam correspondência de falante, inteligibilidade ou fidelidade. [Mapa do áudio](atlas/audio.html).
- **Privacidade.** O arquivo `voice.json` e a declaração contêm a transcrição. O diretório privado contém cópias das referências. Defina quem pode acessá-las e por quanto tempo. Não anexe esses arquivos a relatórios públicos.

## Revisar antes da produção

O [rascunho](../studio/intake.py) vincula o JSON do projeto, os arquivos das cenas e as referências por SHA-256. Os valores iniciais são `authorized=false` e uma validade no passado. Só o operador com direitos sobre esses insumos deve registrar uma decisão afirmativa e uma data de expiração futura com fuso horário em `privado/grant.json`. Mantenha `revoked=true` se houver revogação. Consulte o [contrato completo](PRESENTER.md) e o [mapa de revisão](atlas/projeto.html). Alterar o roteiro ou a mídia exige nova conferência. A declaração local não autentica o titular.

Após autorização válida, execute separadamente a pré-verificação, a renderização e a leitura do recibo.

~~~powershell
python -I -B $nd preflight projeto/video.json --grant privado/grant.json
if ($LASTEXITCODE) { throw 'Não foi possível validar os insumos' }
python -I -B $nd studio projeto/video.json --out previa --preview --clone --avatar liveportrait --lam --grant privado/grant.json
if ($LASTEXITCODE) { throw 'Produção interrompida' }
python -I -B $nd verify previa
if ($LASTEXITCODE) { throw 'Entrega inconsistente' }
python -I -B $nd face-qa previa rosto.json
~~~

Para exigir cobertura de todas as poses e trincas consecutivas, acrescente `--require-all` ao último comando. Uma transição escura pode reduzir a detecção. Leia também a [medição facial](REALISMO.md). Para Full HD, remova `--preview`, escolha outro destino e confira novamente a autorização. Trabalhos protegidos recusam retenção e reaproveitamento do cache de fala.

## Limites por projeto

Até 24 cenas e cinco minutos por render. A montagem de capítulos aceita apenas entregas Kokoro sem apresentador. Em QwenClone, até 160 caracteres por fala, sem troca de identidade entre cenas. A síntese processa lotes consecutivos de até oito falas e revalida a autorização antes e depois de cada lote. O motor recarrega o modelo por lote. O limite de tempo de cada processo continua em 600 s. Expiração ou revogação durante a inferência pode ser percebida apenas após o lote. O Studio descarta o resultado interrompido. Revise ritmo, pronúncia, semelhança e continuidade antes de qualquer uso externo.
