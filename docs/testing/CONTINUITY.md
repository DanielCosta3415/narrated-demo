# M8 · Continuidade de expressão e postura na trilha

Em 20/12/2026 A00 retomou a base 669e31c em codex/studio-v2. Conferiu o checkpoint 33 do Guardian 2.3.0, suas 68 evidências e cinco hashes da rodada anterior. Salvou os marcos 34 antes da voz, 35 antes das renderizações e 36 antes da medição final. A00 implementou a mudança Python sugerida para S08. A interface ficou fora do escopo. Sem instalação, dados pessoais, publicação, alteração de pesos ou serviços externos.

## Ensaio pareado

Dora fictícia e voz sintética Qwen 0.6B local. Dois slides ilustrados, tomadas independentes e pausas. Vídeo facial de 512 × 512 a 30 Hz e composição de 1920 × 1080 a 60 Hz. Os arquivos de mídia e os recibos permanecem fora do Git.

| Tomada | Texto | Início a 60 Hz | Duração + pausa em quadros |
|---|---|---:|---:|
| TrilhaM8-0 | Antes de partir, confira o mapa e veja onde começa a trilha. | 0 | 216 + 15 |
| TrilhaM8-1 | Na primeira ponte, vire à direita. Depois, siga pelo parque até a praça. | 231 | 322 + 21 |

A partir da pasta acima de repo, com o runtime aprovado em $rt e os [modelos locais de voz](CONTINUATION.md), use destinos novos. Os hashes abaixo valem só para estes insumos e entregas.

~~~powershell
$r = Get-Content $rt -Raw | ConvertFrom-Json
$env:PYTHONPATH = (Resolve-Path ort-dml).Path
& $r.python -B repo/plugins/narrated-demo/app/ptbr_show.py Trilha-M8.json 4c21199d6645ecc92e6124ef9a447f4fa8d44846ac7a242694f3e5775264e9c8 face-onnx phones fixture.png Trilha-Base --runtime $rt --device 1 --posture --visuals 7d2a1c78d252bfd4861564f8254b1478f8eec37920ccb4d09041b79de7a44b1f c3cd40c0b82787277ae42d2b3a116884e2b764de8dc08698272a2c0a9605c181
& $r.python -B repo/plugins/narrated-demo/app/ptbr_show.py Trilha-M8.json 4c21199d6645ecc92e6124ef9a447f4fa8d44846ac7a242694f3e5775264e9c8 face-onnx phones fixture.png Trilha-Suave --runtime $rt --device 1 --smooth --visuals 7d2a1c78d252bfd4861564f8254b1478f8eec37920ccb4d09041b79de7a44b1f c3cd40c0b82787277ae42d2b3a116884e2b764de8dc08698272a2c0a9605c181
& $r.python -B repo/tools/check_continuity.py Trilha-Base Trilha-Suave 69ab7531fedd1dfa0bb15b5604f3324bb8d46157c991f84cc419fa8c15083c2c 4c8d816d001a87ba0816e25b17a5fffe067866e5983527e52db1a57c9d716cd8 --runtime $rt --models face-onnx --portrait fixture.png
~~~

## Controles e revisão

O [modo opcional](../models/PTBR.md) opera sobre a trajetória completa do busto, rotações da cabeça e pontos das sobrancelhas. Os ritmos diferentes preservam a antecipação facial antes da transferência de peso. Não há articulação de mãos ou braços. Os dados de postura são contínuos entre slides do mesmo apresentador. Um gesto pode alcançar a pausa adjacente.

Os primeiros testes detectaram diferenças numéricas nos controles protegidos. A00 preservou os tipos escalares originais e aplicou o driver diretamente à expressão da fonte antes de substituir as sobrancelhas. G01 testou os quatro modos em 300 quadros com origem aleatória e identificou que o comparador aceitava um driver que apagava a fonte. A00 incluiu uma segunda origem não nula no comparador e um teste negativo. G01 confirmou a rejeição do defeito nos quatro modos, sem executar inferência. A00 adicionou depois a medição de variação de luminância.

O comparador cobre cadência com postura. Confere os hashes das entregas, as entradas pareadas e o código de reprodução dos movimentos. Reconstrói os alvos labiais e o fechamento vertical das pálpebras com origem nula e outra sintética. Mede a raiz da média dos quadrados da segunda diferença temporal dos controles. Valores menores indicam transições menos abruptas e também podem refletir redução de amplitude. A medida não avalia preferência humana.

| Controle | Postura | Suavizada | Redução |
|---|---:|---:|---:|
| Rotação da cabeça | 0,040576 | 0,024904 | 38,6% |
| Sobrancelhas | 0,00023490 | 0,00014025 | 40,3% |
| Ombros | 0,002129 | 0,001823 | 14,4% |
| Inclinação | 0,006213 | 0,005070 | 18,4% |

Whisper Base local transcreveu “vejam de” para “veja onde” na primeira tomada. A legenda manteve o roteiro. A causa da discrepância exige escuta humana. A segunda transcrição divergiu apenas na grafia e pontuação.

Os quatro picos locais de inclinação com módulo superior a 0,1 permaneceram nos quadros 13, 59, 134 e 232. A excursão total passou de 1,886 para 1,841 em unidades de controle. O giro lateral da cabeça passou de 5,36° para 5,30° de amplitude total.

## Verificação audiovisual

S16 estimou as solturas pelos transientes dos dois WAV em janelas de 5 e 1 ms, sem consultar o vídeo ou alinhador. Atribuiu as palavras pela ordem do texto. As margens indicam ambiguidade local. As cinco marcas do classificador CTC foram 612, 2052, 372, 792 e 3192 ms. Para comparar com a imagem, A00 usou o índice do quadro a 30 Hz dividido por 30 e descontou 3,85 s na segunda tomada. O passo visual é 33,3 ms.

S26 examinou as duas grades Labios.png sem o áudio e sem os índices dos quadros. A00 escolheu janelas de oito quadros a partir de 14, 58, 123, 135 e 207 com base nas marcações acústicas. As primeiras reaberturas nas duas versões ocorreram nas colunas 6, 5, 5, 6 e 6, contando de um. A janela de “mapa” começa fechada. A abertura de “primeira” é estreita e a de “ponte” fica mais evidente um quadro depois.

| Palavra | Soltura local em ms | Quadro global | Imagem menos áudio em ms |
|---|---:|---:|---:|
| partir | 614 ± 4 | 19 | +19,3 |
| mapa | 2054 ± 5 | 62 | +12,7 |
| primeira | 378 ± 8 | 127 | +5,3 |
| ponte | 795 ± 4 | 140 | +21,7 |
| Depois | 3194 ± 5 | 212 | +22,7 |

Os dois vídeos têm 574 quadros de entrega em 9,567 s e 287 quadros de apresentação. PCM e pacotes AAC idênticos entre versões. O verificador mediu atraso global de zero amostras do áudio em relação ao PCM e zero quadros do painel em relação ao rosto nativo. Essas medidas verificam a composição. Os cinco eventos de /p/ cobrem uma amostra dirigida, insuficiente para generalizar a outros sons.

## Pixels e repetibilidade

A média absoluta da segunda diferença de luminância nos vídeos faciais reduzidos para 128 × 128 caiu de 1,171 para 1,021 na região das sobrancelhas (12,9%), de 0,461 para 0,453 no busto (1,9%) e de 3,592 para 3,573 na boca. As regiões fixas incluem rotação, variação de inferência e compressão. S26 e A00 inspecionaram Revisao.png e Cena.png. Os pares parecem semelhantes, sem deformação evidente nas amostras. A fluidez percebida em reprodução contínua ainda exige avaliação humana.

O maior salto da borda direita do blazer subiu de 5 para 8 px. No par 231–232 da versão suavizada, o detector de contraste passa de 408 para 400. A00 conferiu o recorte RGB em x=410, y=376 de 80 × 64, com média de canais e check_cadence.shift. Deslocamento inteiro [0, 0] e diferença média 0,229 em 255. O par 200–201 da base também teve [0, 0]. Há indício de instabilidade na seleção de borda. Não se pode atribuir esse salto ao ombro.

Com o comando do quadro 59 fixo, A00 repetiu quatro inferências por sessão, duas sessões DirectML no dispositivo 1. Antes do H.264, a diferença média absoluta RGB nos pares correspondentes variou de 0,04586 a 0,04620 em 255. Dentro das sessões também houve variação. Há divergência antes da codificação. O operador responsável e a contribuição de cada etapa à diferença do experimento anterior continuam desconhecidos.

## Evidências e continuidade

| Arquivo local | SHA-256 |
|---|---|
| Trilha-Suave/delivery/manifest.json | 4c8d816d001a87ba0816e25b17a5fffe067866e5983527e52db1a57c9d716cd8 |
| Trilha-Suave/delivery/final.mp4 | c848cee800f8243482b0d706f1ca969ce1d508037fe9143f554dc89acfbc0426 |
| Trilha-Suave/host/presenter.mp4 | 6e4808c233af9781a325f9366064aca1ddfd4fcec8bde056f237129afc56adfe |
| Trilha-Suave/Comparativo.mp4 | c93f9657422172a0494b27a6ee5e4225bab16fa6ea336c8a0d8d6b656ea66eda |
| Trilha-qa.json | 64f5a530e469d759b572e27e7d010f5633a127306293ceedef08c40a22f63a92 |
| Trilha-ASR.json | e80e0dce8e9af906d480162ff60f6324aa058e5dac6feb76f4e2d2b099559fd2 |

A00 verificou o inventário de 25 registros com python -B tools/check_inventory.py, sem nova auditoria de licenças. O runtime com STUDIO_RUNTIME executou -B -m unittest discover -s tests -p 'test_*.py' com 88 testes aprovados. O script plugins/narrated-demo/skills/narrated-demo/scripts/test_pipeline.py passou em 9 testes. Nenhum arquivo da v1.0.0 modificado, removido ou renomeado. Sem reinstalação ou G02 de liberação. Próximo ensaio recomendado com falas mais longas, rastreamento por regiões do busto e revisão humana da voz.
