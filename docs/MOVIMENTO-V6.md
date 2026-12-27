# Movimento v6 · Ênfase da fala e microexpressões

A v7 conserva a ênfase descrita aqui. Compare a [fonte do movimento](NEURAL.md) com o [modo de relevo](PRESENTER.md), que tem controle próprio de piscadas.

Consulte a [recalibração labial e os ensaios de três e cinco minutos da v7](MOVIMENTO-V7.md).

Continuação local do checkpoint 35, revisão 73055f5. A referência para as amostras curtas é o [movimento v5](MOVIMENTO-V5.md). Os ensaios anteriores de três e cinco minutos medem a v5.

## Do áudio ao rosto

- [Preparação](../studio/neural.py) usa os níveis RMS do áudio mono de 48 kHz já medidos a cada 1.600 amostras. Um candidato precisa de abertura de pelo menos 0,16, nível de pelo menos 0,012 e contraste de pelo menos 18% em relação à média local. O gesto é uma heurística de intensidade. Não classifica emoções ou intenção.
- Picos próximos competem por intensidade num intervalo de 940 ms. A função calcula as curvas antes de dividir o trabalho em janelas CUDA. Os gestos continuam entre cenas adjacentes com apresentador. Uma cena sem apresentador interrompe essa sequência.
- O pico do comando das sobrancelhas antecede em 85 ms o pico selecionado do áudio. A cabeça acompanha com atraso de 75 ms. A amostragem a 30 Hz e a rede neural influenciam o movimento percebido. Esses tempos descrevem os controles, sem garantir que um detector encontre os mesmos instantes.
- No [renderizador](../studio/portrait_worker.py), cada piscada recebe uma duração determinística própria, com variação de até 14% no parâmetro de largura. O olhar varia levemente durante uma fixação. A assimetria das sobrancelhas responde ao olhar. A rotação periódica de fundo tem menor amplitude.
- A função de projeção labial e os pesos de articulação da v5 foram mantidos. Os controles de ênfase são acrescentados depois do cálculo dos lábios. O áudio não recebe processamento da animação. Na v6 o verificador de linha do tempo lia v2 a v6 e o de duração aceitava v4 a v6.

## Verificação

A revisão G01 identificou que o intervalo entre gestos podia suprimir a primeira ênfase após uma cena sem apresentador. A00 separou essas sequências e adicionou um teste para ausências de 0,5, 0,6 e 1 segundo. O teste de rotação passou a incluir a contribuição da cabeça e das sobrancelhas na transformação final. O limite de 0,30 grau por passo foi exercitado com um sinal sintético de 9.000 poses por perfil. É uma verificação de regressão desse cenário, sem qualificação perceptiva.

A suíte local registrou 109 testes aprovados em ../show11/tests.log. Os testes de [gestos](../tests/test_gestures3.py) também cobrem fala de intensidade constante, silêncio, fechamentos, ordem dos picos e duração das piscadas.

## Amostras na RTX 4050 Laptop

Dois projetos de cerca de 14 segundos, com três cenas cada, retratos sintéticos, LivePortrait, LAM e lote 2. A renderização usou NVENC a 1080p60 com 30 poses por segundo. O pico reservado pelo PyTorch foi de 1.994 MiB por processo. A referência foi ../show9/final. As entregas finais são ../show11/recheck/Alex e ../show11/Dora. A primeira amostra de Alex anterior à correção de continuidade foi excluída.

| Medida MediaPipe | Alex v5 | Alex v6 | Dora v5 | Dora v6 |
|---|---:|---:|---:|---:|
| Detecções | 418/420 | 418/420 | 417/419 | 417/419 |
| Desvio padrão de browOuterUpLeft | 0,00192 | 0,00200 | 0,03653 | 0,03870 |
| Desvio padrão de browOuterUpRight | 0,00177 | 0,00183 | 0,02118 | 0,02230 |
| Média de mouthPucker em round | 0,33593 | 0,29864 | 0,12480 | 0,10697 |
| Abertura média em closed | 0,00157 | 0,00142 | 0,00090 | 0,00079 |
| Segunda diferença absoluta média da abertura | 0,016167 | 0,016159 | 0,017678 | 0,017818 |

A variação das sobrancelhas externas aumentou discretamente. O arredondamento detectado caiu nas 15 poses round de cada amostra. A interpretação é limitada pela variação da síntese, pelas mudanças de orientação da cabeça e pelo tamanho da amostra. Houve duas poses sem detecção em cada vídeo. As medidas não classificam a naturalidade percebida.

Os perfis Kokoro pm_alex e pf_dora, hashes do modelo e do banco de vozes, tempos das falas e visemas coincidem com a referência. Os hashes individuais das seis falas mudaram durante a ressíntese. Os arquivos ../show11/recheck/Alex-metrics.txt e ../show11/Dora-metrics.txt registram as medições. Os relatórios *-face.json nos mesmos diretórios vinculam as medições às mídias e às linhas do tempo.

Os comparativos usam o áudio da v6 e foram decodificados integralmente. A página ../show11/index.html foi verificada offline com Playwright, incluindo seleção dos dois vídeos, meia velocidade, atalho de piscada e largura móvel. Resultado em ../show11/review.log. Não houve ensaio longo da v6 isolada. A v7 foi comparada com a v5 em discursos longos e com a v6 em amostras curtas. A preferência visual permanece em aberto.
