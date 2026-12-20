# M8 · Evidências de 20/12/2026

Registro de A00 sobre o incremento local a partir de 0ac45252d11eb09b27d0815b6bc2232af5727da0. Checkpoint 5 reconciliado sem divergências em 32 evidências. Checkpoint 6 anterior ao render. As 25 entradas do inventário continuam válidas estruturalmente. Revisão adicional de modelos e reprodução em [NEURAL-FACE](../models/NEURAL-FACE.md).

## Material fora do Git e SHA-256

| Arquivo | Digest |
|---|---|
| Neural-Host/presenter.json | 6a33ac3b55e5e2a88de460fd23dacb16963c7d36a1d30cb68579ff5df4d7857a |
| Neural-Host/presenter.mp4 | 1d2286631f06e0ce6087097aa47fecb088bec5c679ed4e1c558f10fe10109205 |
| Neural-Demo/manifest.json | 67c3dde55f61224c3bc98c5a111925d33818c30ce7c1a7bff1d45b657c312e85 |
| Neural-Demo/final.mp4 | 2543f5d671b7ece262f22362de6106df854884083732ab0f1e64605d5a138498 |
| Dora-Sintetica.mp4 | 0ca40a6a9b01cdbea2206dd16fae44269bf18aaa3e78fb6c7bb69b927696e46e |
| face-vram.csv | c24549f992eb3ccc9af68d30338f0cfa9f51caf34247265a7f4a1fd499aa3720 |

## Verificação por A00

- A01. main e v1.0.0 apontam a 224dfc6d3d0387213ebd8b486c728681b5411dbe. Sem alteração em arquivos rastreados na tag. A entrega ilustrada preserva 19b3febd0f6fb83e98a17b349826059efa6154fe3ed3c4edd9b98fed0a25dcdf. Sem reinstalação ou regressão manual completa.
- A07. Inferência real local com DirectML adaptador 1, 528 quadros individuais a 30 fps, 512 × 512, 17,6 s. Geração e codificação em 203,76 s, cerca de 2,59 quadros/s. Maior leitura global da RTX 4050 de 1.310 MiB em 93 amostras nvidia-smi iniciadas após a partida. Não mede pico instantâneo ou uso exclusivo. Na sondagem inicial de seis quadros o tempo após aquecimento ficou em torno de 4,7 s por quadro na CPU e 0,39 s no adaptador 1. Não é benchmark controlado.
- Amostragem em neural-review.png nos quadros 0, 5, 35, 128, 201, 300, 410 e 527. Olhos fecham e reabrem, abertura da boca varia, postura quase frontal e expressão contida. Aparência, roupa e iluminação coerentes nessas amostras. Mãos fora do quadro. Em neural-scenes.png os quadros 120, 495 e 1004 mostram abertura, captura e encerramento sem sobreposição da apresentadora ao conteúdo.
- A08. A partir da pasta acima de repo, executar o Python do runtime com -B repo/tools/check_face_demo.py Neural-Host Studio-2-Demo/speech.wav seguido do digest do recibo e caminho do runtime.json. Correlação de Pearson entre RMS por janela de 1.600 amostras e área escura na boca decodificada em 516 janelas centrais. Maior valor de 0,8354 em zero quadros, entre −6 e +6. Nos vizinhos −1 e +1 os valores foram 0,6570 e 0,6653. Sensível a sombra e pose, específico deste enquadramento. Não mede identificação de visemas nem comprova sincronismo perceptual.
- A09. Híbrido H.264 1920 × 1080 a 60 fps com 1.056 timestamps conferidos e AAC mono 48 kHz. FFmpeg loudnorm mediu −16,80 LUFS e −1,70 dBTP. A cópia avulsa Dora-Sintetica.mp4 combina vídeo de Neural-Host e áudio do híbrido com FFmpeg -map 0:v -map 1:a -c copy. Decodificação integral sem erro, início 0 e duração 17,6 s em ambas as trilhas. SHA-256 do AAC preservado nos dois vídeos e na origem 4dedf477fab584f32a0b2636d1d121d4d5f685f0f7fa8fa3f5556862354938ec.
- Inventário via python -B tools/check_inventory.py, 9 testes de plugins/narrated-demo/skills/narrated-demo/scripts/test_pipeline.py e 40 em -B -m unittest discover -s tests -p 'test_*.py' no Python do runtime com STUDIO_RUNTIME. Todos passaram após a correção.

## Revisão independente e decisão

G01 analisou neural_face.py a26aa4bf e hybrid.py d70ac9f5. Reproduziu a aceitação de campos extras, adaptador negativo e tempo inválido em recibo explicitamente confiado. A00 fechou o esquema e acrescentou testes. G01 reconferiu hybrid.py 7ee5239c, aceitou o recibo real, rejeitou sete variações inválidas e confirmou os hashes de seis saídas, vínculos com origem e renderizadores, legendas e timeline. O auditor não repetiu inferência, decodificação ou avaliação perceptual.

A00 aceita o incremento experimental restrito a esta demonstração. A07 e M8 continuam parciais. Avaliação humana contínua de voz, naturalidade, alinhamento fonético, outras identidades, falha por falta de VRAM e distribuição permanecem não verificadas. Próximo ensaio com roteiro foneticamente anotado e síntese autorizada, mantendo o contrato de proveniência e medindo desvios por visema. G02 não executado. Sem publicação.
