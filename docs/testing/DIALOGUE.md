# M8 · Perguntas e retomadas em português brasileiro

Base local 31b9785 na branch codex/studio-v2, Guardian 2.3.0. A00 retomou o checkpoint 19 e conferiu as 59 evidências, o anexo e os quatro hashes de Dora-Cadencia. Checkpoint 20 antes da síntese, 21 antes do controle e 22 com as primeiras proteções de borda. O inventário R01–R25 passou na checagem estrutural. Sem nova dependência, download, autorização de identidade pessoal, implantação ou revisão jurídica. A00 assumiu o adaptador Python. O roteador sugeriu S16, que avaliou o PCM. S26 e G01 têm escopos distintos de revisão. Sem mudança de interface web ou release.

## Experimento A07/A08

Duas tomadas locais inéditas com Qwen 0.6B e a referência sintética fixada de Dora. Na primeira, uma pergunta sobre o pedido precede a conferência do nome. Na segunda, a pergunta sobre um produto precede uma sequência mais rápida de instruções. O plano usa pausas finais de 19 e 24 quadros. A primeira tomada orientou a direção. Fixamos os parâmetros de diálogo em cf51dd01 antes de examinar o alinhamento da segunda. A revisão posterior de limites de cena impede classificar o ensaio inteiro como cego.

Reprodução a partir da pasta acima de repo, com os ambientes locais verificados e $rt do [ensaio de voz](CONTINUATION.md). Para refazer a voz, gerar em novos diretórios, atualizar os recibos do plano e revisar os hashes antes de executar. Os comandos abaixo usam os slides e tomadas preservados, não distribuídos. Os destinos de geração devem ser novos.

~~~powershell
$r = Get-Content $rt -Raw | ConvertFrom-Json
$env:PYTHONPATH = (Resolve-Path ort-dml).Path
& $r.python -B repo/plugins/narrated-demo/app/ptbr_show.py Perguntas-M8.json c595f39742cfa9c425a64ac74f05fde9aec5eaca1c5ae7c6f0f6c14624cac1bf face-onnx phones fixture.png Perguntas-Base --runtime $rt --device 1 --cadence --visuals e9382243926ae0430c49ade845d9c46f3641625a34102dc37e0cfdaf32ffb83b 3df0e42e7dbc47c7aa4c555fd60d30194601857c3d4db72050b84709a3500beb
& $r.python -B repo/plugins/narrated-demo/app/ptbr_show.py Perguntas-M8.json c595f39742cfa9c425a64ac74f05fde9aec5eaca1c5ae7c6f0f6c14624cac1bf face-onnx phones fixture.png Perguntas-Dialogo --runtime $rt --device 1 --dialogue --visuals e9382243926ae0430c49ade845d9c46f3641625a34102dc37e0cfdaf32ffb83b 3df0e42e7dbc47c7aa4c555fd60d30194601857c3d4db72050b84709a3500beb
~~~

## Acústica e voz

S16 examinou PCM16 mono 48 kHz, 157.600 e 200.000 amostras, sem ler vídeo ou trilha. Já havia contexto parcial do alinhador na primeira fala. RMS e diferenças em 1 ms, FFT Hann de 4 ms entre 2 e 11,25 kHz. A −50 dBFS, pausas locais de 1.624 a 2.044 ms e 1.474 a 2.270 ms. A variação de −55 a −45 dBFS produziu durações de 397–427 e 793–811 ms. A separação entre âncoras do alinhador foi de 520 e 980 ms. Esses valores incluem partes dos sons vizinhos.

Whisper Base local via voice_asr.py sobre Perguntas-Base/speech.wav produziu Perguntas-ASR.json, SHA-256 0b14b4764d4f9027e3d25f8242f6e2ac17f09b02f7567a6fe59b100fade2de07. A transcrição não preservou as interrogações e omitiu a conjunção antes de “salve”. O alinhador também não atribuiu evento a “um” na segunda pergunta. Não é possível atribuir as divergências à síntese ou ao reconhecimento sem escuta. Legendas mantidas conforme os textos dos recibos.

## Comparação local em 20/12/2026

~~~powershell
& $r.python -B repo/tools/check_cadence.py Perguntas-Base Perguntas-Dialogo bedf9545e3b1db8ca002bfa0dd051de4fead0e228088a1c7d0e4166c362462d8 050ede3e5de22d9f91fceca9539f4d424b95cbd27ea76df131c9e1f99db13663 --runtime $rt --dialogue
~~~

Ambas as entregas passaram pela decodificação integral. São 490 quadros a 60 Hz em 1920 × 1080, 245 quadros faciais a 30 Hz em 512 × 512 e 8,167 s. Controle em 153,91 s e diálogo em 155,45 s. As duas versões têm o mesmo PCM, AAC por hash de pacotes, trilha fonética e alvos labiais. As correlações globais deram zero amostras de atraso e zero quadros de deslocamento do painel. Método e limites em [Cadência](CADENCE.md).

S26 recebeu apenas as imagens para leitura visual sem tempos acústicos. Nas grades Labios.png de cada versão, as linhas cobrem quadros 9–16, 31–38 e 133–140. A primeira separação central após fechamento ficou nas colunas 5, 6 e 5, contando de um. A00 cruzou essas observações com as estimativas acústicas de S16. A segunda cena começa no quadro 216 a 60 Hz, aos 3.600 ms.

| Palavra | Soltura local de /p/ em ms | Quadro nativo global | PTS menos soltura |
|---|---|---|---|
| pedido | 406 (403–409) | 13 | +27,3 ms |
| pronto | 1175 (1172–1181) | 36 | +25,0 ms |
| produto | 938 (935–941) | 137 | +28,7 ms |

Mesmos índices em ambos os modos. A fenda em “pronto” é tênue e mais clara no quadro seguinte. O desvio médio de 27 ms para três casos deve ser interpretado com a resolução visual de 33,3 ms. Não ajustar toda a fala por esse valor.

A00 e S26 inspecionaram Revisao.png e Cena.png. No comparativo, cadência à esquerda e diálogo à direita. Preparação assimétrica nos quadros 44 e 147, discreta descida do rosto em 64 e 181, olhos fechados à direita no 157 e em reabertura no 161. Cabelo e roupa estáveis nas amostras. O movimento da roupa permaneceu sutil. A amplitude estimada pelas bordas foi de 12 e 10 pixels nas laterais em ambas as versões. O salto máximo aumentou de 3 e 5 para 4 e 6 pixels. A medida pode variar com a compressão. Sem evidência de maior fluidez, preferência humana, braços ou mãos.

| Evidência privada | SHA-256 |
|---|---|
| Perguntas-Base/delivery/final.mp4 | 7007b78bc83fe6662e29057d3e353194a0363717c153bd7d85ea9b910dc1c4b7 |
| Perguntas-Dialogo/delivery/final.mp4 | b5cb30e8aae7be1c47a75b14db7f4bacc16098d18ec36fddfc031828e3b1a2df |
| Perguntas-Dialogo/host/presenter.mp4 | 3bec4f91853686bab2ddf415e486ee7ab0d0bcf5d44031df2307abdb0df81d9d |
| Perguntas-Dialogo/Comparativo.mp4 | dff921db7222e60238811f4993b68ab1c67ae8dab92fbfe6ee052563d0c99bd4 |

## G01 e proveniência

O auditor reproduziu elevação excessiva do ombro no corte e influência de energia da cena seguinte. A00 aplicou a atenuação de borda e limitou a janela antes da geração candidata com dialogue.py 15806a467525b40aedd6347d1d0c4e483cff1a312aa1ad8973802fc908b3d380. O G01 confirmou o primeiro ajuste e apontou a suavização anterior da trilha. A00 excluiu os últimos seis quadros da janela de energia da resposta e corrigiu o bloqueio de piscadas posteriores por transições descartadas. A cadência de base ainda mantém continuidade entre cenas. A nova proteção trata a decisão de acentuar a retomada.

O código final c130447d8e25982a4728b33743791d08b0a6e29bef8506e87d3593bfa9d876f8 reproduziu os 245 vetores de controle do ensaio, SHA-256 a7404c6728cf26e510c4376d487981299be35725b183102446595ad71b8d9dbc em float64 little-endian. Sem repetir a inferência neural depois desses dois ajustes. Próximo ensaio sugerido com respostas curtas junto ao corte e revisão humana em velocidade normal.

G01 reconferiu a proteção de energia e a piscada descartada em memória. Os sete testes de diálogo passaram. A00 executou python -B tools/check_inventory.py, python -B plugins/narrated-demo/skills/narrated-demo/scripts/test_pipeline.py (9 testes) e, no Python do runtime com STUDIO_RUNTIME sem o PYTHONPATH DirectML, -B -m unittest discover -s tests -p 'test_*.py' (74 testes). Todos passaram. git diff --check sem erros e comparação DMR com v1.0.0 sem diferenças. Sem reinstalação, rollback real, G02 ou publicação.
