# M8 · Prosódia e validação temporal em PT-BR

Retomada de 48e830f e checkpoint 11, 47 evidências íntegras. Checkpoint 12 antes do novo render. A00 manteve o escopo de A07/A08 apesar da triagem de baixa confiança para S02. S16 avaliou o WAV sem vídeo, S26 avaliou os lábios sem áudio e G01 conferiu o incremento. Não há serviço adicional nem troca de modelos. A v1 permanece isolada.

## Reprodução e limites

Seguir [o procedimento PT-BR](../models/PTBR.md) com BR-edition.json e destino novo. O modo script_ctc_ptbr_v2 usa autocorrelação de janelas de 50 ms, com estimativa relativa à mediana da voz e suavização. A altura estimada modula sobrancelhas e inclinação. Foram ajustados o olhar, o sorriso e a recuperação das pálpebras. A liberação de /p/ e /b/ passou a ser mais rápida que a de /m/. A detecção depende do símbolo acústico. Uma estimativa lexical sem símbolo mantém o controle conservador. Não há inferência de estado emocional nem gestos corporais novos.

O verificador abaixo só atende os dois vídeos anotados, com diretórios privados ao lado de repo. As leituras visuais estão vinculadas a hashes exatos. Para outra renderização obter e conferir novas anotações. Não reaproveitar a grade anterior sem verificação.

~~~powershell
& $r.python -B -X utf8 repo/tools/check_ptbr_sync.py Dora-Studio --runtime $rt
& $r.python -B -X utf8 repo/tools/check_ptbr_sync.py Dora-Prosodia --runtime $rt
~~~

O áudio é o mesmo nas duas versões. S16 analisou o PCM mono sintético de 48 kHz com FFT Hann de 6 ms a cada 2 ms. Estimou as solturas por transientes acima de 900 Hz e investigou nasais com janelas de 24 ms. Para S26 o FFmpeg recortou o MP4 nativo com crop=96:56:212:266,scale=80:48,tile=12x21. As grades mouth-grid.png e second-grid.png têm 244 quadros úteis numerados a partir de zero. O mesmo agente leu as duas em sequência. A00 associou as reaberturas próximas à sequência do roteiro. Nenhuma dessas leituras usa phones.json como referência temporal. O desenvolvimento usou esta amostra e teve acesso à análise acústica. Não é um teste de generalização nem uma anotação humana independente.

| Palavra | Áudio em ms | Quadro anterior | Quadro novo | Diferença anterior em ms | Diferença nova em ms |
|---|---:|---:|---:|---:|---:|
| Para | 449 | indefinido | 14 | — | +17,7 |
| pedido | 1141 | 35 | 34 | +25,7 | −7,7 |
| pressione | 2662 | 81 | 80 | +38,0 | +4,7 |
| botão | 3202 | 98 | 96 | +64,7 | −2,0 |
| pronto | 4683 | 142 | 141 | +50,3 | +17,0 |

Diferença positiva significa reabertura observada depois do som. A média dos valores absolutos das quatro palavras com leitura pareada foi de 44,7 para 7,8 ms. Para as cinco novas foi 9,8 ms. O instante usado é o início do primeiro quadro com abertura percebida. Cada quadro dura 33,3 ms. A janela de leitura cobre o quadro anterior até o atual, incorpora a incerteza de áudio e estende um quadro adicional para leituras moderadas (98 anterior, 34 e 96 novas). Não interpretar a média como precisão inferior a um quadro. Os centros nasais de confirme, nome, mensagem e confirmação foram estimados em 2100, 2480, 6275 e 7255 ms. A área escura nessa região é apenas descritiva, sem inferir erro de tempo em /m/.

## Controles e resultados

Passaram os 9 testes do pipeline e os 55 da suíte do Studio.

Em ambos os vídeos, a correlação cruzada entre o WAV e o AAC decodificado apontou zero amostras de atraso global e correlação 0,99999. No recorte da boca, a menor diferença de intensidades entre vídeo nativo e composição ocorreu a zero quadros na busca de ±6 quadros a 30 fps. Isso mede o transporte, sem garantir sincronismo por fonema. O vídeo novo levou 101,28 s com as tomadas preservadas. São 244 quadros nativos e 488 em Full HD a 60 fps. AAC preservado. A00 inspecionou Prosodia-revisao.png nos quadros 14, 80, 96, 150, 156 e 221. Aberturas antecipadas, expressão de pergunta e sorriso final mais visíveis. Dentes discretamente expostos no repouso inicial. Identidade visual, iluminação e roupa estáveis nessas amostras. Mãos fora de quadro. Escuta e julgamento humano contínuo pendentes.

G01 conferiu sete arquivos de cada manifesto, vínculos e cálculo pareado. Identificou viés do escore de atraso em trechos curtos. A00 normalizou pela energia na interseção. G01 confirmou nove controles de −100, 0 e +100 ms em três durações e rejeição de áudio alheio. Testes incluem vídeo deslocado ±3 quadros, estático, silêncio, tons e contraste entre oclusivas e nasal. O auditor não repetiu inferência ou decodificação. A00 repetiu os dois verificadores sem mudança nos relatórios.

Regressão com python -B tools/check_inventory.py para 25 entradas, python -B plugins/narrated-demo/skills/narrated-demo/scripts/test_pipeline.py e Python do runtime com STUDIO_RUNTIME e -B -m unittest discover -s tests -p 'test_*.py'. Nenhuma alteração, remoção ou renomeação na tag v1.0.0. Sem G02 ou publicação. A07 e A08 permanecem parciais até revisão perceptual e validação em material reservado com outros ritmos e encontros consonantais.

| Evidência fora do Git | SHA-256 |
|---|---|
| Dora-Prosodia/delivery/manifest.json | 2b34f9145acc21f2c069a2564334bdb6f775cc8443abff27d122fd6773008454 |
| Dora-Prosodia/delivery/final.mp4 | c57774bdcf08002b93f9fd19728c77a84c21920380684b83df57c7327d68889b |
| Dora-Prosodia/Dora.mp4 | f2a0e37d4e4cd43dff606dc135c95438a23e1c56614ac3d425dcac4de13fcc43 |
| Dora-Prosodia/Comparativo.mp4 | f498837c7a938140d39a96d979ddaa7d5bb7e9af4b5b25b86d2272ba755ee7a3 |
| Dora-Prosodia-sync.json | c48fd48fd964d68a8326af2c15519082e5bad91ff011fc0c2ef8c125a16a024f |
| Dora-Studio-sync.json | e9af60e74536268374387b1d47fef99389c2462286b712654b4c0ec44b62fef7 |
