# Narrated Demo Studio · prévia local

O caminho experimental combina imagens, trechos de vídeo e uma narração pronta. A v1 continua com seu próprio plugin, instalador, capturador, síntese e critérios de aprovação. Nenhum comando do Studio foi registrado no Codex. Não há inferência de avatar nem clonagem nesta entrega.

## Guia de execução

Use Windows x64, Python 3.12 e um runtime confiável do [plugin v1](../README.md). A edição usa apenas a biblioteca padrão e os executáveis FFmpeg e FFprobe 9.0.2 com hashes da v1. Para criar um tutorial antes da importação, confirme também o diagnóstico do ambiente de voz. Leia [o impedimento local de ONNX](testing/RESULTS.md) antes de avaliar o instalador. Não execute com administrador nem use entradas de desconhecidos.

Em uma sessão do Codex com acesso ao checkout peça a preparação de um JSON para a CLI abaixo, informe a pasta local de mídias autorizadas, cenas, cortes, narração e saída nova. Revise o JSON. A skill antiga continua orientando apenas o fluxo original. Nenhum texto da página, mídia ou legenda deve virar um comando.

Execute a partir da raiz do checkout. Substitua os caminhos de exemplo por pastas privadas fora do Git. As pastas pai devem existir.

```powershell
$app = "plugins/narrated-demo/app"
$runtime = "$env:LOCALAPPDATA/NarratedDemo/runtime/runtime.json"
$work = "D:/Estudio"
$project = "$work/projeto/project.json"
$output = "$work/render-01"
$hash = python -B "$app/studio.py" $project $output --runtime $runtime
if ($LASTEXITCODE -ne 0) { throw "Falha na edição" }
python -B "$app/studio.py" $project $output --runtime $runtime --check $hash
```

Guarde o hash do manifesto separadamente. A opção `--check` reconfere fontes, metadados, ferramentas, arquivos, decodificação e tempos sem escrever. Não autentica a pessoa que produziu o vídeo. Uma revisão exige pasta nova. Para reverter use a v1 sem reaproveitar seu diretório de saída. Não há serviço em execução após a CLI terminar.

## Contrato executável

```json
{
  "schema_version": 2,
  "audio": "narracao.wav",
  "scenes": [
    {"source":"inicio.png","frames":60,"caption":"Como salvar um pedido"},
    {"source":"captura.mp4","start":60,"frames":120,
     "caption":"Preencha a descrição.","caption_frames":[12,108],
     "pip":{"source":"marca.png","frames":60}},
    {"source":"fim.png","frames":60}
  ]
}
```

- Arquivos simples na pasta do JSON, sem subpastas ou links. Até 12 cenas, 60 segundos no total, entradas até 512 MiB por arquivo e 4096 × 2160 pixels de área. Aceita PNG estático ou MP4 H.264 sem rotação. Use exportação PNG dos slides, sem macros ou HTML. Evite mídias pessoais. A aplicação não isola decoders em uma sandbox própria.
- `start` começa em zero e usa a grade de 60 FPS depois da conversão. A duração é `frames`. Intervalos começam inclusivos e terminam exclusivos. A composição faz corte seco, preserva aspecto e centraliza com barras pretas. PiP PNG opcional começa com a cena e ocupa até 480 × 270 no alto à direita com margem de 32 pixels.
- Uma legenda opcional por cena em texto simples imprimível de até 180 caracteres, sem marcas HTML ou chaves. `caption_frames` local à cena. Se omitido, cobre a cena inteira. SRT e VTT externos. Sem legendas embutidas nesta CLI.
- A trilha dos MP4 é descartada. Sem `audio`, sai apenas vídeo. WAV mestre mono PCM16 a 48 kHz deve ter exatamente 800 amostras por quadro, neste caso 192.000. Sem normalização implícita. Confirmar volume antes e depois. Cada processo de mídia tem timeout de 180 s. Falhas descartam o estágio temporário. Interrupção forçada pode deixar resíduos.
- Entrega final.mp4, preview.png do primeiro quadro, captions.srt e .vtt, timeline.json, qa.json e manifest.json. A cadência de saída não descreve a aquisição. Revalidar um resultado não equivale a cache incremental por cena.

## Importar um tutorial da v1

```powershell
python -B "$app/tutorial_slides.py" "$work/Dora" "$work/inicio.png" "$work/fim.png" "$work/projeto"
```

A pasta de origem deve ser confiável e conter o resultado integral da v1 com QA, uma unidade, falas antes/durante/depois e três legendas contidas nos intervalos. O importador usa o MP4 final e a timeline para conferir a aprovação técnica e copia master.mp4 e narration.wav sem alterar a origem. Os slides substituem as pausas visuais da abertura e do encerramento. O arquivo origin.json registra os hashes na importação. A v1 não autentica os dois intermediários individualmente. Use a pasta preservada da execução original. Execute a CLI de renderização em seguida.

## Mapa do projeto

- [Microexpressões e gestos experimentais de ombros](testing/G01-GESTURES.md)

- [Prosódia, comparação temporal e revisão G01](testing/G01-PROSODIA.md)

- [Novos roteiros sintéticos em PT-BR](models/PTBR.md) · [resultados e auditoria G01](testing/G01-PTBR.md)

- [Sincronização por fonemas e visemas](models/VISEMES.md) · [comparação com o checkpoint 7 e G01](testing/G01-VISEMES.md)

- [Apresentadora neural experimental](models/NEURAL-FACE.md) · [evidências e revisão independente M8](testing/G01-FACE.md)

- [Baseline e escopo](operations/BASELINE.md) · [resultados e bloqueios](testing/RESULTS.md) · [revisão G01](testing/G01.md)
- [Inventário e matriz de tecnologias](research/REPOSITORY-INVENTORY.md) · [licenças e SBOM parcial](licensing/MATRIX.md)
- [Requisitos, testes e roteiro M0–M11](requirements/STUDIO.md) · [C4, sequência, ADRs, contratos e ameaças](architecture/STUDIO.md)
- [Edição e apresentações](integrations/EDITING.md) · [modelos, hardware e avaliação](models/AI.md)
