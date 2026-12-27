# Ensaios de três e cinco minutos · histórico v4

Para reproduzir um ensaio novo com retratos, prepare a [declaração por projeto](REFERENCIAS.md) e confira o [protocolo v7](MOVIMENTO-V7.md). Os resultados abaixo pertencem à v4.

Consulte a [recalibração labial e os ensaios de três e cinco minutos da v7](MOVIMENTO-V7.md).

Consulte os [resultados dos ensaios de três e cinco minutos com a v5](MOVIMENTO-V5.md#ensaios-de-três-e-cinco-minutos-com-movimento-v5).

Os ensaios descritos nesta página usaram o movimento v4. O [ensaio anterior](REALISMO.md) documenta a versão v3, inclusive os limites de resolução do LivePortrait. O Studio permanece local e separado do plugin estável.

## Mudanças observáveis

- O [controle de atenção](../studio/portrait_worker.py) alterna pequenas mudanças de foco e retornos para perto da câmera a intervalos de 1,15 a 3,45 s. A transição dos olhos leva 120 ms. A cabeça começa a acompanhar com atraso de 120 ms e faz a transição em 680 ms. Os tempos são parâmetros da animação. A semente por perfil e o relógio global evitam reiniciar o gesto ao trocar de janela.
- O [filtro da boca](../studio/neural.py) combina a pose central e as duas vizinhas para reduzir oscilações breves. Cada vizinha recebe peso de 16% na abertura e 21% no arredondamento. A suavização só se aplica a três poses abertas consecutivas da mesma cena. O fechamento permanece no tempo original.
- As vozes continuam no Kokoro em português brasileiro. Os fonemas orientam a articulação, o LAM usa uma cópia do áudio na CPU e o LivePortrait anima o retrato na GPU. O vídeo apresenta cada pose de 30 Hz em dois quadros a 60 fps. O MediaPipe mede uma imagem por pose após a composição.

## Como repetir localmente

Use os projetos [Biblioteca, Alex](../experiments/long/Alex.json) e [Da ideia ao vídeo, Dora](../experiments/long/Dora.json). Ambos usam slides com painel. Cada minuto fecha em 3.600 quadros. A revisão do modelo de voz afeta a duração da fala, portanto valide o encaixe antes de renderizar. Siga as instruções de [preparação](STUDIO.md) e [licenças e modelos](REALISMO.md). Para cada arquivo use um retrato autorizado e uma declaração local válida vinculada ao projeto. Mantenha fotos, declarações e entregas fora do Git.

Na raiz da árvore de desenvolvimento, substitua os caminhos abaixo pelos ambientes instalados. Escolha um diretório de saída novo. Para Dora use o projeto e a declaração correspondentes, --voice Dora e --seconds 300.

~~~powershell
python -B -m studio experiments/long/Alex.json --runtime ../rt/runtime.json --out ../ensaio/Alex --encoder h264_nvenc --grant ../permissoes/Alex.json --avatar-runtime ../portrait-runtime5 --torch-packages ../voice-lab3/venv/Lib/site-packages --portrait-batch 2 --lam-runtime ../lam7
python -B -m tools.long_qa --folder ../ensaio/Alex --seconds 180 --voice Alex --out ../ensaio/Alex-proof.json
$rt = Get-Content ../rt/runtime.json -Raw | ConvertFrom-Json
& ../mp7/venv/Scripts/python.exe -B tools/face_qa.py --video-dir ../ensaio/Alex --model ../mp7/face_landmarker.task --ffmpeg $rt.ffmpeg --out ../ensaio/Alex-face.json
~~~

O [validador de duração](../tools/long_qa.py) confere os hashes e a análise de decodificação gravada pelo Studio. O perfil de ensaio exige RTX 4050 Laptop, lote 2, NVENC, áudio mono de 48 kHz, duração exata nos dois fluxos, cadência constante e continuidade das cenas, legendas e janelas. O [medidor facial](../tools/face_qa.py) decodifica o vídeo novamente. Ele agrupa cortes de mesma região e paridade, mede a diferença entre as bordas e exclui trios de poses que cruzam cortes ou contêm falha de detecção. Use --require-all para rejeitar cobertura incompleta.

## Comparação com o checkpoint 21

Produzimos dois pares de amostras de cerca de 14 s com o mesmo texto, início e quantidade de amostras de fala por cena. Conferimos os hashes dos arquivos dos quatro recibos. Os perfis, o modelo e o banco de vozes coincidem. A ressíntese gerou hashes de áudio diferentes, portanto o ensaio inclui a variação do sintetizador. Os comparativos usam só a faixa nova.

| Medida | Alex v3 | Alex v4 | Dora v3 | Dora v4 |
|---|---:|---:|---:|---:|
| Detecções por poses avaliadas | 418/420 | 418/420 | 417/419 | 417/419 |
| Trios válidos | 412 | 412 | 411 | 411 |
| Segunda diferença absoluta média | 0,02045 | 0,01612 | 0,02223 | 0,01774 |
| Percentil 95 | 0,08196 | 0,06592 | 0,09085 | 0,07279 |
| Abertura média em closed | 0,0016 | 0,0017 | 0,0010 | 0,0011 |
| Abertura média em open | 0,0950 | 0,0935 | 0,1012 | 0,1000 |
| mouthPucker em round | 0,2809 | 0,1768 | 0,1092 | 0,0959 |

A abertura é a distância entre pontos 13 e 14 dividida pela distância entre os cantos externos dos olhos. A segunda diferença absoluta média caiu 21,2% em Alex e 20,2% em Dora. Essa medida também pode cair quando há menos movimento intencional. O arredondamento estimado em round caiu, sobretudo em Alex. Vale ouvir os sons arredondados e observar a boca em meia velocidade. O coeficiente do detector não mede a profundidade física dos lábios. A preferência visual requer avaliação humana.

Os relatórios locais de comparação ficam em ../show8/show7-*-face.json e ../show8/show8-Short*-face.json. O detector usou MediaPipe 0.10.32 e o mesmo modelo nas quatro análises.

## Produção longa na RTX 4050 Laptop

Executamos um roteiro por perfil com fotografias sintéticas frontais. O objetivo foi exercitar as janelas de produção e o limite do Studio. As durações incluem os intervalos entre as falas.

| Indicador | Alex | Dora |
|---|---:|---:|
| Voz original Kokoro, velocidade 1 | pm_alex | pf_dora |
| Cenas e janelas | 15 em 3 | 20 em 5 |
| Duração total | 180 s | 300 s |
| Áudio de fala antes da montagem | 163,5 s | 256,475 s |
| Quadros H.264 1080p60 | 10.800 | 18.000 |
| Volume integrado em LUFS | −16,79 | −16,77 |
| Pico verdadeiro em dBTP | −1,42 | −1,41 |
| Etapa de avatar | 1.029,27 s | 1.246,03 s |
| Soma das etapas | 20 min 41 s | 28 min 07 s |
| Pico alocado pelo PyTorch | 1.617,82 MiB | 1.617,94 MiB |
| Pico reservado pelo PyTorch | 1.994 MiB | 1.994 MiB |

Os tempos incluem concorrência, em particular a produção dos dois comparativos durante o trabalho do Alex. Os picos são por processo. Não representam toda a memória da placa. Os arquivos foram decodificados integralmente uma segunda vez com FFmpeg, incluindo áudio e vídeo, com término no instante previsto e zero descartes ou duplicações reportados. Esse teste verifica a reprodução técnica. Cada pose permanece por dois quadros por projeto.

### Evidências locais

- ../show8/index.html abre as quatro produções com controles de velocidade. O teste offline ../show8/review.cjs verificou metadados, meia velocidade, seleção, salto para a última troca de janela e largura de 390 px. Resultado em ../show8/playwright.log.
- Em ../show8, os arquivos Alex-proof.json e Dora-proof.json identificam as saídas, suas janelas e hashes. Os arquivos *-decode.log registram a segunda decodificação e *-face.json contêm as medições faciais.
- ../show8/tests.log registra 101 testes do Studio. Os cinco arquivos ../studio8-base-test_*.log somam 39 casos. ../studio8-base-voices.log registra captura e retomada com os dois perfis.
- SHA-256 do MP4 de Alex `0d2ccff223ed6ce9a161eb14446d897f4c2b520745a90b682464c4116d3f9846`.
- SHA-256 do MP4 de Dora `33e6461ca759de03206b3a0e7b04a63c6b5f28246b5ff2185325c0591c890993`.

### Cobertura e revisão

| Verificação | Alex | Dora |
|---|---:|---:|
| Poses detectadas | 5.400/5.400 | 9.000/9.000 |
| Trios consecutivos válidos | 5.370 | 8.960 |
| Transições com detecção nos dois lados | 14 | 19 |
| Abertura média em closed | 0,00178 | 0,00070 |
| Abertura média em open | 0,10144 | 0,10510 |
| Maior mudança de abertura nas trocas de minuto | 0,00232 ou menos | 0,00041 ou menos |

O primeiro corte de minuto de Alex coincide com uma piscada. A sequência de dez poses em ../show8/blink.jpg mostra fechamento e reabertura em torno da troca, de acordo com a curva calculada. Cobertura integral indica que o detector encontrou um rosto em cada pose. Ela não certifica sincronismo de todos os fonemas ou naturalidade percebida durante os oito minutos.

A00 integrou os controles, gerou as entregas e conferiu os dois relatórios faciais. S16 implementou a verificação de duração. G01 revisou os testes de continuidade e cobertura e verificou 12 hashes, os dois recibos e a identidade dos perfis, modelo e vozes em relação ao checkpoint 21. O relatório facial da Dora ficou pronto após a revisão G01. Não houve publicação. Os dois ensaios não cobrem todas as combinações de voz, duração e retrato.
