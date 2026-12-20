# M8 · Ênfase durante a fala contínua em PT-BR

A00 retomou o checkpoint 44 do Guardian em 20/12/2026, na revisão 9ec32e4. As 75 evidências e os sete arquivos do ensaio Luz conferiram. O documento mestre já lido mantém o mesmo SHA-256. A triagem classificou o desenvolvimento como de baixo risco. A00 assumiu a implementação Python e a integração. Sem interface nova, instalação, serviço externo, publicação ou mídia pessoal. Checkpoint 45 antes da voz, 46 antes da referência e 47 após a correção das bordas.

## Ensaio local

Dora fictícia com voz sintética Qwen 0.6B, duas ilustrações próprias e duas tomadas. Os índices de início e as durações da tabela usam o relógio de 60 Hz.

| Tomada | Texto | Início | Fala + pausa |
|---|---|---:|---:|
| PincelM8-0 | O pincel fino deixa um traço leve no papel. | 0 | 164 + 18 |
| PincelM8-1 | O pincel largo espalha a tinta por toda a página. | 182 | 178 + 17 |

No [ambiente local](CONTINUATION.md), execute a partir da pasta acima de repo com o runtime aprovado em $rt. Use destinos novos. Os hashes são específicos destes arquivos. Ao repetir com outras tomadas, confira os novos hashes antes de executar.

~~~powershell
$r = Get-Content $rt -Raw | ConvertFrom-Json
$env:PYTHONPATH = (Resolve-Path ort-dml).Path
& $r.python -B repo/plugins/narrated-demo/app/ptbr_show.py Pincel-M8.json d8d0060ac3e8606562a28e51f1074069e7f0e892ab43777f6878675a47a48992 face-onnx phones fixture.png Pincel-Base --runtime $rt --device 1 --recovery --visuals e111c3b3ad507b7850a1a87550ad6cba5d2214ca47183edb24376e302cfa2e53 4cbfbeacbb3cdccd28619daea6d2f42cc8c26ac357ac4ff613633b533aeca8c2
& $r.python -B repo/plugins/narrated-demo/app/ptbr_show.py Pincel-M8.json d8d0060ac3e8606562a28e51f1074069e7f0e892ab43777f6878675a47a48992 face-onnx phones fixture.png Pincel-Foco --runtime $rt --device 1 --emphasis --visuals e111c3b3ad507b7850a1a87550ad6cba5d2214ca47183edb24376e302cfa2e53 4cbfbeacbb3cdccd28619daea6d2f42cc8c26ac357ac4ff613633b533aeca8c2
& $r.python -B repo/tools/check_continuity.py Pincel-Base Pincel-Foco 69fd034b39bd8a9193674384347dd25039c5e91215a685e4aa29408825861bb2 ca3a1df78e47853d07e39530a38c3ac9a3aac43bd4440426a5a752fbb3cd00eb --runtime $rt --emphasis
~~~

## Movimento e limites

A [opção de ênfase](../models/PTBR.md) acrescenta gestos entre as retomadas sem alterar os modos anteriores. A seleção ordena máximos locais de energia suavizada pela intensidade e pela variação da altura da voz. Exclui picos sem variação tonal suficiente, próximos de retomadas ou com forte sinal de pergunta ou piscada. Reserva ao menos 39 quadros nativos entre destaques. Um contorno tonal fraco recebe influência do gesto anterior para evitar repetições mecânicas. Não há reconhecimento de intenção, alvo visual, braços ou mãos.

A00 reproduziu a direção a 30 Hz a partir do PCM e da trilha fonética. Houve uma retomada no quadro 100. Os três destaques adicionais usaram os dois sinais de deslocamento horizontal. A tabela indica os quadros de maior diferença absoluta de cada controle em relação à referência. A última coluna expressa a alteração máxima de rotação lateral em graus.

| Pico | Sinal | Olhar | Sobrancelha central | Ombro esquerdo | Ombro direito | Giro |
|---:|---:|---:|---:|---:|---:|---:|
| 20 | + | 15 | 17 | 25 | 21 | 1,37° |
| 59 | − | 54 | 56 | 60 | 64 | 1,82° |
| 155 | − | 150 | 152 | 156 | 160 | 1,45° |

A segunda diferença temporal RMS dos controles aumentou de 0,02893 para 0,03494 na pose e de 0,00322 para 0,00481 nos ombros. O movimento é mais pronunciado. A preferência por uma direção depende de avaliação humana.

G01 reproduziu um corte de gesto no fim de uma sequência sintética de 90 quadros. No pico 81 a diferença final de inclinação era 0,463. A00 aplicou atenuação nas extremidades globais com margem de oito quadros para a filtragem de corpo e cabeça. G01 reconferiu os picos 9, 45 e 81 e encontrou pose, corpo e expressão idênticos à referência nos extremos, mantendo os gestos internos. Também verificou a rejeição de recibos inválidos. Não realizou inferência.

## Verificação de voz e imagem

Whisper Base local transcreveu os dois textos integralmente de acordo com o roteiro. O reconhecimento não comprova qualidade de dicção. S16 estimou as solturas de /p/ pelos transientes e pelo espectro em janelas de 1 ms dos WAV, sem vídeo nem alinhamento. Atribuiu os eventos às palavras pela ordem da fala. A00 selecionou janelas de oito quadros começando em 8, 65, 73, 99, 125, 143 e 158.

S26 examinou as grades sem áudio nem tempos de referência. As colunas de reabertura nas duas versões foram 6, 6, 2, 6, 5, incerta e 5. A00 converteu o início de cada quadro a 30 Hz em tempo local, descontando 182/60 segundos na segunda tomada. As margens acústicas são estimativas locais. A grade visual tem resolução de 33,3 ms.

| Palavra | Soltura local em ms | Quadro global | Imagem menos áudio em ms |
|---|---:|---:|---:|
| pincel fino | 413 ± 2 | 13 | +20,3 |
| papel, primeiro /p/ | 2304 ± 2 | 70 | +29,3 |
| papel, segundo /p/ | 2460 ± 2 | 74 | +6,7 |
| pincel largo | 415 ± 2 | 104 | +18,3 |
| espalha | 1252 ± 4 | 129 | +14,7 |
| por | 1851 ± 2 | inconclusivo | — |
| página | 2375 ± 3 | 162 | −8,3 |

Em “por”, S26 não conseguiu distinguir uma abertura da linha de contato dos lábios projetados. A00 ampliou os quadros 143 a 154 em Por.png e manteve o resultado inconclusivo. Em “página”, a faixa clara surge no quadro 162 e a abertura fica mais evidente no 163 (+25 ms). Não há base para generalização a outros fonemas ou locutores.

A00 executou o comparador nos dois vídeos de 377 quadros a 60 Hz e 1920 × 1080. O rosto é nativo de 512 × 512 a 30 Hz. A última imagem é usada uma vez na composição de duração ímpar. Os alvos labiais e o movimento vertical das pálpebras coincidiram em 189 quadros com duas origens de expressão. Os controles medidos nos quadros 90 a 109 em torno da retomada ficaram iguais. PCM e pacotes AAC são idênticos. Os atrasos globais medidos na montagem foram zero amostras de áudio e zero quadros do painel facial.

Nos 12 pares de recortes de 80 × 64, o deslocamento horizontal do recorte nasal foi −4 px no quadro 21 e +5 px no quadro 60. A região esquerda do blazer deslocou-se −6 px no eixo horizontal e −2 px no vertical no quadro 156. Esses valores comparam regiões de imagem, sem localizar articulações. S26 percebeu o desvio do olhar, pouca mudança nos ombros e dentes pouco definidos. Não observou deformação grosseira nas imagens estáticas. O comparativo normal usa o áudio original. Enfase.mp4 apresenta em meia velocidade e sem áudio os intervalos 6–36, 45–75 e 141–171. Ambos foram decodificados com FFmpeg.

## Evidências locais

| Arquivo | SHA-256 |
|---|---|
| Pincel-Foco/delivery/manifest.json | ca3a1df78e47853d07e39530a38c3ac9a3aac43bd4440426a5a752fbb3cd00eb |
| Pincel-Foco/delivery/final.mp4 | 3c284da6782fb0088a7d2de181e2521d1ed0c230045bd37549ee330d6ce9c956 |
| Pincel-Foco/host/presenter.mp4 | a61105bff97b286292a8f3c70f954b0fc56e11695f2170f3fb24cd6f3a981c13 |
| Pincel-Foco/Comparativo.mp4 | 4d6dc24022597e674b85867a14b0653e8d10107e3773f1f6c07dbaf2f32d0911 |
| Pincel-Foco/Enfase.mp4 | 3fe0ff8d43558680a5e2777ce9d56aa59899dc6e381566d90823466c0c72b0fe |
| Pincel-qa.json | 85b6bc37630197e149790739c37bbcd3a0c7920eba5fca51529a8cd54b23c893 |
| Pincel-ASR.json | 80f60a9551283249fcf2057f63aa4fae57408fad9c7998bf2a9c00ea002e4c37 |

O runtime local com STUDIO_RUNTIME executou -B -m unittest discover -s tests -p 'test_*.py' com 97 testes aprovados. O script plugins/narrated-demo/skills/narrated-demo/scripts/test_pipeline.py passou nos nove testes. A00 verificou os 25 registros com python -B tools/check_inventory.py, sem reauditar licenças. Nenhum arquivo da v1.0.0 foi removido, modificado ou renomeado. Sem reinstalação ou G02 de liberação. Próximo ensaio recomendado com /p/ antes de vogais arredondadas, avaliação de ombros em fala mais longa e revisão humana da naturalidade.
