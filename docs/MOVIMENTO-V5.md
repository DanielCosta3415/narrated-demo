# Movimento v5 · Arredondamento e expressão facial

Os ensaios v5 continuam como referência da primeira calibração. Para a projeção atual consulte a [v7](MOVIMENTO-V7.md). O [preparo da foto](REFERENCIAS.md) altera o recorte e deve ser mantido fixo em comparações.

Histórico da v5. A [v6](MOVIMENTO-V6.md) mudou os gestos. A [v7](MOVIMENTO-V7.md) recalibrou os lábios e repetiu os ensaios longos.

A referência é o movimento v4 dos [ensaios do checkpoint 26](ENSAIOS-LONGOS.md), integrado em 5da5bdf. O checkpoint 27 registrou essa integração. A nova calibração é local e usa dois retratos sintéticos frontais.

## Caminho de execução

1. O Kokoro original continua gerando a fala e os tempos de articulação. O LAM corrige as poses a partir de uma cópia do sinal. Os perfis continuam em português brasileiro, velocidade 1, com pm_alex e pf_dora.
2. [settle](../studio/neural.py) mantém o filtro da mandíbula. Para arredondamento, reduz o peso de cada vizinho de 21% até 8% em um pico isolado forte. A redução cresce entre 0,34 e 0,80 e depende da diferença para o maior vizinho. Até 0,34, limite da contribuição isolada do LAM, os pesos são os da v4. O filtro continua sem interpolar através de um fechamento.
3. [projection](../studio/portrait_worker.py) aplica uma curva suave no mesmo intervalo. A amplitude máxima de deslocamento em profundidade dos pontos latentes 20 e 17 passa de 0,010 para 0,0118 no Alex e 0,0112 na Dora. O deslocamento some com a mandíbula fechada. A rede labial também recebe o arredondamento, portanto a abertura visual pode variar.
4. A piscada reduz temporariamente a elevação das sobrancelhas e acompanha um pequeno movimento das bochechas. O viés lateral das sobrancelhas varia com o olhar e o tempo global. A modulação representa uma escolha de animação, sem inferir sentimentos.
5. Nessa revisão os recibos indicavam v5 pela linha do tempo. A leitura aceitava v2 a v5 e o verificador de duração aceitava v4 e v5.

## Método de comparação

Os projetos curtos usam três cenas com painel, vídeo e retorno ao painel. As referências são ../show8/ShortAlex e ../show8/ShortDora. As novas saídas ficam em ../show9/final. A primeira tentativa, anterior à proteção para sinais fracos sugerida na revisão G01, foi excluída dos resultados.

Para nova medição, siga o [procedimento de preparação](REALISMO.md) com LAM, lote 2 e NVENC. Execute [face_qa.py](../tools/face_qa.py) sobre cada saída. O script local ../show9/final/check.py recebe Alex ou Dora a partir da raiz do projeto. Confere hashes dos arquivos, perfis, modelo, vozes, relógios, visemas, cortes e versão do detector. O comparativo lado a lado reproduz apenas a nova faixa de áudio.

## Resultados na RTX 4050 Laptop

| Média ou contagem | Alex v4 | Alex v5 | Dora v4 | Dora v5 |
|---|---:|---:|---:|---:|
| Poses detectadas | 418/420 | 418/420 | 417/419 | 417/419 |
| mouthPucker em round, 15 poses por amostra | 0,17680 | 0,33593 | 0,09586 | 0,12480 |
| mouthPucker em narrow, 22 poses Alex e 25 Dora | 0,10776 | 0,22531 | 0,06937 | 0,11341 |
| Largura normalizada em round | 0,51869 | 0,50725 | 0,53965 | 0,53464 |
| Abertura em open | 0,09352 | 0,09342 | 0,10001 | 0,09959 |
| Abertura em closed | 0,00172 | 0,00157 | 0,00106 | 0,00090 |
| Segunda diferença absoluta da abertura | 0,01612 | 0,01617 | 0,01774 | 0,01768 |

O arredondamento estimado aumentou enquanto a largura caiu em round. A oscilação média de abertura subiu ligeiramente no Alex e caiu na Dora. A diferença não estabelece preferência visual. Cada amostra tem cerca de 14 s, com duas poses sem detecção e complete=false. As seis falas têm hashes diferentes dos originais apesar dos perfis e tempos iguais. O resultado inclui variação da síntese. Os resultados de três e cinco minutos da v5 são apresentados a seguir.

A00 aplicou a correção sugerida por G01 e repetiu as medições. O registro ../show9/tests.log contém 104 testes aprovados. Em ../show9/final, os arquivos Alex-metrics.txt e Dora-metrics.txt detalham as medições e os arquivos *-face.json associam os dados aos hashes das saídas. Os dois comparativos foram decodificados integralmente. O teste offline review.cjs abriu index.html, verificou seleção, meia velocidade, pausa e largura móvel. O pico reservado pelo PyTorch foi 1.994 MiB por processo.

## Ensaios de três e cinco minutos com movimento v5

Em 26 de dezembro de 2026, a revisão 1119d10 foi testada no Windows com LivePortrait, LAM, lote 2, NVENC e a RTX 4050 Laptop. Repetimos os mesmos [projetos da v4](ENSAIOS-LONGOS.md) com os retratos sintéticos e as vozes originais. Cada pose é exibida por dois quadros. Os vídeos completos são H.264 em 1920 × 1080 a 60 fps com áudio AAC mono a 48 kHz.

| Indicador | Alex | Dora |
|---|---:|---:|
| Perfil Kokoro | pm_alex | pf_dora |
| Duração exata de áudio e vídeo | 180 s | 300 s |
| Cenas / janelas de animação | 15 / 3 | 20 / 5 |
| Quadros decodificados | 10.800 | 18.000 |
| Detecções MediaPipe | 5.400 de 5.400 | 9.000 de 9.000 |
| Transições detectadas nos dois lados | 14 de 14 | 19 de 19 |
| Maior mudança de abertura na troca de minuto | 0,002009 | 0,000859 |
| Volume integrado / pico verdadeiro | −16,79 LUFS / −1,44 dBTP | −16,78 LUFS / −1,40 dBTP |
| Pico reservado pelo PyTorch por processo | 1.994 MiB | 1.994 MiB |
| Tempo da etapa de avatar | 772,05 s | 1.224,97 s |
| Soma das etapas de produção | 16 min 24 s | 27 min 39 s |

A preparação da Dora começou durante a produção do Alex. Os tempos não isolam o efeito da v5 no desempenho. A segunda decodificação integral com FFmpeg terminou sem erros e sem descartes ou duplicações reportados nos dois arquivos.

### Comparação com os ensaios longos da v4

| Medida média | Alex v4 | Alex v5 | Dora v4 | Dora v5 |
|---|---:|---:|---:|---:|
| mouthPucker em round | 0,106320 | 0,213092 | 0,065699 | 0,088712 |
| mouthPucker em narrow | 0,138198 | 0,255165 | 0,079859 | 0,141125 |
| Largura normalizada em round | 0,532068 | 0,524093 | 0,552224 | 0,548181 |
| Abertura em closed | 0,001784 | 0,001777 | 0,000698 | 0,000669 |
| Segunda diferença absoluta da abertura | 0,020371 | 0,020523 | 0,019755 | 0,019867 |

Nas 185 poses round de Alex e nas 340 de Dora, o arredondamento detectado aumentou e a largura média diminuiu. A variação média da abertura em trios de poses consecutivas subiu menos de 1% nos dois vídeos. A cobertura completa não mede preferência humana, profundidade física ou sincronismo perceptivo de cada fonema. Cada voz foi ensaiada em uma duração.

Os hashes do modelo e do banco de vozes, o perfil, os tempos fonéticos, a contagem de amostras por fala e as legendas coincidiram com a v4. As 35 falas foram sintetizadas novamente e todos os hashes individuais diferiram. A comparação inclui essa variação.

### Evidências locais do ensaio v5

- Em ../show10, os diretórios Alex e Dora contêm as entregas completas. Os relatórios *-proof.json, *-face.json e *-decode.log registram a verificação do recibo, a medição facial e a segunda decodificação.
- Na raiz do projeto, execute o Python do runtime com -B ../show10/compare.py Alex ou Dora para conferir os pares de entregas locais. Os arquivos *-comparison.txt registram os resultados. O script compara também os hashes das mídias e das linhas do tempo usados pelo detector.
- ../show10/qa-tests.log registra 44 testes focados em movimento, duração, medição, LAM, vozes e visemas. O teste Playwright offline em ../show10/review.cjs verificou a página index.html com as quatro durações, a seleção, meia velocidade, salto e largura móvel. Resultado em review.log.
- Os comparativos decodificados de 24 s e 36 s mostram o início, três segundos antes e depois de cada troca de minuto e os seis segundos finais. Usam somente o áudio da v5 com fades curtos entre trechos.
- SHA-256 de Alex v5 `fa62559a41fb72ae31b26fb2235b391f0dc7024e096408167bce9b4b0b142ccb`.
- SHA-256 de Dora v5 `f7f6266d81c53bc9283d479a7820525b7203972f1dd7b8b3f5574200c19e4b82`.

G01 recalculou os hashes dos 24 arquivos dos quatro recibos e conferiu as medições por cena. A00 reconferiu o aumento da média de mouthPucker em round nas 15 cenas de Alex e nas 20 de Dora. Entre todas as transições da Dora, a maior mudança de abertura passou de 0,000947 para 0,000990. Esse máximo abrange também cortes dentro de cada minuto. O achado foi mantido como limite da interpretação, sem alterar a animação. A revisão independente usou os registros de decodificação de A00.
