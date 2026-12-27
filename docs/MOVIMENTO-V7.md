# Movimento v7 · Recalibração dos lábios

Os resultados desta página usam os perfis originais. Os [ensaios posteriores com referências](STUDIO-RESULTADOS.md) mantêm a versão do movimento, mas usam outro recorte de foto e incluem QwenClone com controle acústico. Não compare cobertura como se os estímulos fossem idênticos.

A [sequência facial](atlas/facial.html) mostra o caminho dos visemas às poses. A [renderização](atlas/gpu.html) aplica a projeção. Os diretórios show citados abaixo são evidências privadas da execução original, ausentes do repositório. Para uma execução nova, use os comandos dos [ensaios longos](ENSAIOS-LONGOS.md) e os dois projetos versionados.

Continuação do checkpoint 37 sobre o commit b105c16 do checkpoint 38. A mudança incide no deslocamento em profundidade dos pontos latentes 17 e 20 do LivePortrait. A [v6](MOVIMENTO-V6.md) continua responsável pelos gestos guiados pela intensidade da fala, pelo olhar e pelas piscadas.

## O que mudou

Na função [projection](../studio/portrait_worker.py) o ganho de Alex passou de 0,00180 para 0,00235. O de Dora passou de 0,00120 para 0,00195. A calibração dá um incremento maior à Dora, cuja perda relativa no ensaio curto da v6 foi maior. A amplitude máxima em coordenadas latentes passou a 0,01235 e 0,01195, respectivamente. São ajustes empíricos para dois retratos frontais sintéticos.

A curva suave existente mantém a resposta anterior até 0,34 e chega ao ganho completo em 0,80. O deslocamento zera com a mandíbula fechada. Não foram alterados o filtro de articulação, a inferência LAM, o Kokoro ou as curvas de gesto. O Studio grava a versão 7 na linha do tempo e aceita versões 2 a 7 na leitura. O verificador longo aceita versões 4 a 7.

O [teste de regressão](../tests/test_gestures3.py) compara os deslocamentos com os ganhos da v6 nos dois perfis, incluindo mandíbula fechada, intensidades fracas e tempos próximos de trocas de minuto. A comparação do código com b105c16 em ../show12/controls.py identificou apenas projection como função modificada no processo CUDA. Em neural.py mudaram a versão gravada e as versões aceitas. A preservação dos controles não exige que pixels ou medições do detector coincidam entre sínteses diferentes.

## Amostras curtas contra a v6

| Medida | Alex v6 | Alex v7 | Dora v6 | Dora v7 |
|---|---:|---:|---:|---:|
| Poses detectadas | 418/420 | 418/420 | 417/419 | 417/419 |
| mouthPucker médio em round | 0,29864 | 0,36120 | 0,10697 | 0,13660 |
| mouthPucker médio em narrow | 0,22219 | 0,25597 | 0,10854 | 0,14757 |
| Abertura em closed | 0,00142 | 0,00131 | 0,00079 | 0,00090 |
| Desvio padrão de browOuterUpLeft | 0,00200 | 0,00204 | 0,03870 | 0,03715 |
| Desvio padrão de browOuterUpRight | 0,00183 | 0,00179 | 0,02230 | 0,02196 |

As amostras de aproximadamente 14 s contêm 15 poses round por perfil. Cada vídeo teve duas poses sem detecção. Os pares comparam ../show11/recheck/Alex e ../show11/Dora com as saídas de ../show12/short. O script local short/check.py verifica os recibos, os tempos e os perfis. As medições ficam em short/Alex-metrics.txt e short/Dora-metrics.txt.

## Discursos longos na RTX 4050 Laptop

A referência de longa duração é a [v5](MOVIMENTO-V5.md), última versão com os mesmos roteiros de três e cinco minutos. A comparação longa inclui as mudanças expressivas da v6. Para repetir, use os projetos, permissões e comandos dos [ensaios longos](ENSAIOS-LONGOS.md) em um diretório novo, com LAM, lote 2, NVENC e o ambiente local autorizado.

| Indicador v7 | Alex | Dora |
|---|---:|---:|
| Perfil Kokoro | pm_alex | pf_dora |
| Duração de áudio e vídeo | 180 s | 300 s |
| Quadros H.264 a 1080p60 | 10.800 | 18.000 |
| Detecções por pose | 5.400/5.400 | 9.000/9.000 |
| Transições medidas nos dois lados | 14/14 | 19/19 |
| Trios consecutivos válidos | 5.370 | 8.960 |
| Volume integrado / pico verdadeiro | −16,80 LUFS / −1,38 dBTP | −16,78 LUFS / −1,40 dBTP |
| Soma das etapas de produção | 16 min 19 s | 27 min 26 s |
| Pico reservado pelo PyTorch por processo | 1.994 MiB | 1.994 MiB |

| Média | Alex v5 | Alex v7 | Dora v5 | Dora v7 |
|---|---:|---:|---:|---:|
| mouthPucker em round | 0,213092 | 0,249924 | 0,088712 | 0,107993 |
| mouthPucker em narrow | 0,255165 | 0,286144 | 0,141125 | 0,185442 |
| Largura relativa em round | 0,524093 | 0,521335 | 0,548181 | 0,545657 |
| Abertura relativa em closed | 0,001777 | 0,001778 | 0,000669 | 0,000645 |
| Segunda diferença absoluta de abertura | 0,020523 | 0,020549 | 0,019867 | 0,019975 |

Em 185 poses round de Alex e 340 de Dora, o indicador de arredondamento aumentou 17,3% e 21,7%, respectivamente. O aumento ocorreu em 13 das 15 cenas de Alex e nas 20 da Dora. A variação média da abertura subiu 0,13% e 0,54%. As medidas de imagem não estabelecem profundidade física, preferência humana ou ausência de exagero.

Em todos os pares, os perfis, o modelo e o banco de vozes coincidem com a referência. Os relógios de fala e os visemas também coincidem. As 35 falas longas e as seis curtas foram sintetizadas de novo, com hashes de áudio diferentes. Essa variação e as mudanças de pose influenciam o detector. Houve sobreposição parcial de processamento. Não use os tempos para isolar desempenho da versão.

## Evidências locais

- A partir da raiz do projeto, o Python do runtime com -B ../show12/compare.py Alex ou Dora confere os arquivos dos ensaios longos contra ../show10. As saídas em ../show12 incluem *-comparison.txt, *-proof.json, *-face.json e *-decode.log. Uma segunda decodificação de áudio e vídeo terminou sem erros, descartes ou duplicações registrados.
- ../show12/tests.log registra 110 testes aprovados. Os quatro comparativos foram decodificados na íntegra. O Playwright offline em ../show12/review.cjs abriu os seis vídeos, conferiu duração, meia velocidade, seleção, saltos de minuto e largura móvel. A página local index.html usa áudio da v7 nos comparativos. Os trechos longos mostram o início, o entorno de cada minuto e o fim.
- SHA-256 do MP4 longo de Alex `fc54fb3193d15a429d9dfcb5b1e33d070bcd86ecdf2e48a01979428ce1e1c203`.
- SHA-256 do MP4 longo de Dora `4bb41b3408a4b5ac4b60f9c2af2f4b78ea34679a8289822c1de7d9c5db5e2b34`.

G01 conferiu os 48 hashes dos arquivos dos oito recibos e os vínculos aos relatórios de medição. Nas amostras curtas da v7, a transição no quadro 604 de Alex e a do quadro 601 de Dora ficaram sem medição nos dois lados. Mantivemos o resultado como cobertura parcial. Todas as poses round desses clipes foram detectadas. A revisão usou os registros de decodificação de A00 e não incluiu julgamento de naturalidade.
