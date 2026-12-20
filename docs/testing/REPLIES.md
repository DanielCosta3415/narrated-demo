# M8 · Respostas curtas e corte sem pausa

Em 20/12/2026 A00 retomou o checkpoint 24, revisão b19b5ec, Guardian 2.3.0. As 62 evidências e os hashes da entrega de diálogo conferiram. Checkpoints 25 antes do Qwen e 26 antes da inferência facial. Inventário estrutural R01–R25 conferido. A00 executou o trabalho Python sugerido para S08, sem interface web ou implantação. S16 analisou áudio, G01 revisou a implementação e S26 avaliou fotogramas. Não houve novos pesos, dependências, serviços, dados pessoais ou alteração da instalação.

## Reprodução com material sintético local

Na pasta acima de repo, com $rt verificado conforme [ambiente de voz](CONTINUATION.md), o Python de voice-env executou voice_clone.py Dora studio-project/narration.wav qwen06 para CurtaM8-0 e CurtaM8-1. As entradas foram “Posso confirmar? Sim.” e “Preciso pagar? Não.”. Os textos foram enviados individualmente por stdin em UTF-8. O plano privado Curtas-M8.json vincula os hashes de voice.json a cada slide e define pausas de zero e 15 quadros. Uma nova síntese exige revisar voz, plano e hashes. Os exemplos pressupõem as tomadas preservadas e destinos novos.

~~~powershell
$r = Get-Content $rt -Raw | ConvertFrom-Json
$env:PYTHONPATH = (Resolve-Path ort-dml).Path
& $r.python -B repo/plugins/narrated-demo/app/ptbr_show.py Curtas-M8.json 8153bafcf507bb523fae4cf7153acab181fd0a5bf47a1881cdb6adca9da0135e face-onnx phones fixture.png Curtas-Base --runtime $rt --device 1 --dialogue --visuals cb5157af55d9889d02739ba91fec8ce83ecb79450f71c3850bc3201751b34f7b d1309b6e0ac2019698dfd95fe246a2ef015b3b06428146de09e23fbe2fe0a42a
& $r.python -B repo/plugins/narrated-demo/app/ptbr_show.py Curtas-M8.json 8153bafcf507bb523fae4cf7153acab181fd0a5bf47a1881cdb6adca9da0135e face-onnx phones fixture.png Curtas-Respostas --runtime $rt --device 1 --replies --visuals cb5157af55d9889d02739ba91fec8ce83ecb79450f71c3850bc3201751b34f7b d1309b6e0ac2019698dfd95fe246a2ef015b3b06428146de09e23fbe2fe0a42a
~~~

O movimento é aplicado aos pontos faciais, à pose 3D e ao volume aprendido dos ombros antes da decodificação. Uma curva de seno ao quadrado reduz o deslocamento nas extremidades e a amplitude é menor em janelas curtas. A direção dos olhos compensa parcialmente o movimento lateral. A inclinação dos ombros acompanha com atraso. A camada específica de respostas preserva os quatro alvos de boca. O modo de diálogo continua disponível sem alteração.

S16 analisou os WAVs em memória, com RMS em 10, 5 e 1 ms, diferenças e FFT de 5 ms com janela Hann. A resposta afirmativa foi localizada aproximadamente entre 1.732 e 2.107 ms e a negativa entre 1.535 e 1.875 ms locais. Pausas acústicas estimadas em 365 ± 10 e 90 ± 25 ms. As separações de 580 e 540 ms entre âncoras incluem sons vizinhos. Whisper Base local reproduziu as quatro frases com pontuação em Curtas-ASR.json, SHA-256 110918a1db5f9fb160d1e6138f731d0c77ecdf63b6ace4aeae1ee6da2e949b32. Escuta humana pendente.

## Resultados locais

~~~powershell
& $r.python -B repo/tools/check_cadence.py Curtas-Base Curtas-Respostas da950953541028c8943b7f0fc9bd091f2696e82dc3afe6b070a5fbbfbf21b93e 5e61e2ce44d2efa4c167dee6ca4003814de590adcc2311dd0830e02e90d64b3e --runtime $rt --replies
~~~

As duas entregas passaram pela decodificação integral de 266 quadros em 1920 × 1080 a 60 Hz. A fonte neural tem 133 quadros de 512 × 512 a 30 Hz. Duração de 4,433 s. Controle em 90,31 s e nova direção em 91,39 s. Mesmas trilhas fonéticas, PCM, AAC e alvos labiais. O método de [cadência](CADENCE.md) mediu deslocamento global zero no áudio e no painel. O digest de replies.py no recibo coincide com o da reprodução dos controles, 20037b4f02ec885a95f6885b1936525dbc50c00690ecd19d5b4ebf106871990d.

A00 comparou a região nasal nos vídeos nativos em escala de cinza. Para reproduzir, recortar 108 × 82 em (202, 196) com FFmpeg e localizar na candidata a janela de 76 × 50 com menor diferença absoluta média em relação ao centro do recorte de controle, em passos de um pixel até ±16. É uma aproximação da mudança de pose sujeita a compressão e deformação, sem calibração anatômica.

| Gesto | Quadros de controle adicional | Deslocamento relativo ao modo de diálogo |
|---|---|---|
| Sim | 49–65 | 4 px abaixo no quadro 56 e 3 acima no 62 |
| Não | 110–123 | 5 px à esquerda no 115 e 8 à direita no 119 |

Nos quadros 65–69 o deslocamento estimado foi zero em ambos os eixos. O corte no quadro 135 da saída corresponde a 67,5 quadros nativos. G01 testou 25 combinações de início e roteiro, preservação da boca, limites e recuo para diálogo. Sem bloqueio nesses controles. O movimento herdado pode continuar no corte.

S26 observou a reabertura dos lábios na coluna 6 das duas grades Labios.png, que começam no quadro 89. A00 comparou o quadro 94 (3.133,3 ms) à soltura de /p/ em “pagar” estimada por S16 aos 866 ± 2 ms locais mais 2.250 ms de deslocamento. Diferença aparente de +17,3 ms em um evento com resolução visual de 33,3 ms. Não generalizar. A00 e S26 examinaram os seis pares de Revisao.png e a cena. Pose e olhar mudam sutilmente, ombros quase alinhados, sem distorção evidente nas amostras. Os saltos máximos da borda esquerda e direita passaram de 3 e 6 px para 5 e 5 px. Fluidez, preferência e naturalidade em velocidade normal seguem sem avaliação humana. Braços e mãos fora do quadro.

| Arquivo local | SHA-256 |
|---|---|
| Curtas-Base/delivery/final.mp4 | c41e17279fd831051d20ee1531e671f66c7772d8bf9bec667e265cdd403457cf |
| Curtas-Respostas/delivery/final.mp4 | 86fce4fa9f43775388f69c8faf1045684bebc8205d151f07f2c26c699e4cacd6 |
| Curtas-Respostas/host/presenter.mp4 | 0a5b0a5fb2b172ee5f00982e1176e97e75d5579d11a9cc6eb6f449652e503518 |
| Curtas-Respostas/Comparativo.mp4 | 7452ff8a4ab407ddd1d56e000ec80659ab9c99095a1a3e0356b932b478565645 |

Na raiz Git, python -B tools/check_inventory.py, python -B plugins/narrated-demo/skills/narrated-demo/scripts/test_pipeline.py (9 testes) e Python do runtime com STUDIO_RUNTIME e -B -m unittest discover -s tests -p 'test_*.py' (78 testes) passaram. Sem nova execução do instalador, rollback real, G02 ou publicação. Próximo ensaio recomendado com mais durações e foco no deslocamento das lapelas durante os gestos.
