# Movimento v5 · Arredondamento e expressão facial

A referência é o movimento v4 dos [ensaios do checkpoint 26](ENSAIOS-LONGOS.md), integrado em 5da5bdf. O checkpoint 27 registrou essa integração. A nova calibração é local e usa dois retratos sintéticos frontais.

## Caminho de execução

1. O Kokoro original continua gerando a fala e os tempos de articulação. O LAM corrige as poses a partir de uma cópia do sinal. Os perfis continuam em português brasileiro, velocidade 1, com pm_alex e pf_dora.
2. [settle](../studio/neural.py) mantém o filtro da mandíbula. Para arredondamento, reduz o peso de cada vizinho de 21% até 8% em um pico isolado forte. A redução cresce entre 0,34 e 0,80 e depende da diferença para o maior vizinho. Até 0,34, limite da contribuição isolada do LAM, os pesos são os da v4. O filtro continua sem interpolar através de um fechamento.
3. [projection](../studio/portrait_worker.py) aplica uma curva suave no mesmo intervalo. A amplitude máxima de deslocamento em profundidade dos pontos latentes 20 e 17 passa de 0,010 para 0,0118 no Alex e 0,0112 na Dora. O deslocamento some com a mandíbula fechada. A rede labial também recebe o arredondamento, portanto a abertura visual pode variar.
4. A piscada reduz temporariamente a elevação das sobrancelhas e acompanha um pequeno movimento das bochechas. O viés lateral das sobrancelhas varia com o olhar e o tempo global. A modulação representa uma escolha de animação, sem inferir sentimentos.
5. Os novos recibos referenciam movimento v5 pela linha do tempo. A leitura continua aceitando v2 a v5. O verificador específico de duração aceita v4 e v5.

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

O arredondamento estimado aumentou enquanto a largura caiu em round. A oscilação média de abertura subiu ligeiramente no Alex e caiu na Dora. A diferença não estabelece preferência visual. Cada amostra tem cerca de 14 s, com duas poses sem detecção e complete=false. As seis falas têm hashes diferentes dos originais apesar dos perfis e tempos iguais. O resultado inclui variação da síntese. Os ensaios anteriores de três e cinco minutos continuam sendo evidência exclusiva da v4.

A00 aplicou a correção sugerida por G01 e repetiu as medições. O registro ../show9/tests.log contém 104 testes aprovados. Em ../show9/final, os arquivos Alex-metrics.txt e Dora-metrics.txt detalham as medições e os arquivos *-face.json associam os dados aos hashes das saídas. Os dois comparativos foram decodificados integralmente. O teste offline review.cjs abriu index.html, verificou seleção, meia velocidade, pausa e largura móvel. O pico reservado pelo PyTorch foi 1.994 MiB por processo.
