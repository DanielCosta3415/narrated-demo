# M8 · Postura e microexpressões em falas de durações diferentes

Base f04fc08 em codex/studio-v2, 20/12/2026. Guardian 2.3.0, checkpoint 28 com 65 evidências sem divergência e hashes do vídeo, rosto e comparativo de Curtas-Respostas conferidos. Checkpoint 29 antes do Qwen, 30 e 31 durante a preparação dos experimentos. A00 assumiu a implementação Python sugerida para S08. Sem interface web, instalação, serviço, exposição de mídia, mudança de pesos ou release. Inventário R01–R25 conferido estruturalmente, sem reauditar as licenças. O marco permanece experimental.

## Configuração e reprodução

Referência sintética Dora, Qwen 0.6B local e dois roteiros novos. “Abra o mapa.” dura 68 quadros a 60 Hz. “Agora, marque o ponto de partida e escolha o melhor caminho.” dura 226. Pausas adicionais de 12 e 21 quadros. As tomadas MapaM8-0 e MapaM8-1 foram geradas com voice_clone.py conforme o [ambiente de voz](CONTINUATION.md). O segundo trecho começa no quadro 80. Os planos privados vinculam os recibos às legendas e identificam os slides locais. Para repetir com outros arquivos, verificar de novo os hashes e usar destinos novos.

Na pasta acima de repo, com o runtime local aprovado em $rt, use os comandos abaixo para o ensaio pareado. A grade do mapa cruza o cabeçalho dos slides originais. Os vídeos de ensaio ficam reservados para medição.

~~~powershell
$r = Get-Content $rt -Raw | ConvertFrom-Json
$env:PYTHONPATH = (Resolve-Path ort-dml).Path
& $r.python -B repo/plugins/narrated-demo/app/ptbr_show.py Rotas-M8.json a00699121e1006a09d394599aebb70c06fe1bdf656437ba63ee4f11b449d2692 face-onnx phones fixture.png Rotas-Base --runtime $rt --device 1 --cadence --visuals 81ad8fff491d3376f689f6e752f2e6055fc6c55325ce678174858f16b4c46385 11be99e4dd4256c456d669fc1467a85f492308a9927f0e94fd6c78b6230a21cf
& $r.python -B repo/plugins/narrated-demo/app/ptbr_show.py Rotas-M8.json a00699121e1006a09d394599aebb70c06fe1bdf656437ba63ee4f11b449d2692 face-onnx phones fixture.png Rotas-Postura --runtime $rt --device 1 --posture --visuals 81ad8fff491d3376f689f6e752f2e6055fc6c55325ce678174858f16b4c46385 11be99e4dd4256c456d669fc1467a85f492308a9927f0e94fd6c78b6230a21cf
& $r.python -B repo/tools/check_cadence.py Rotas-Base Rotas-Postura dc36eefb3574ef20fe319e01579adde08a1ec47a7f26100f902fef3ad38490c8 7a73cc80428f6edee32297d62dff46513943fcb90921d21c703188f533232bde --runtime $rt --posture
~~~

Para a entrega, a grade fica restrita ao mapa. O plano atualizado usa RotaFinal-0.png e RotaFinal-1.png.

~~~powershell
& $r.python -B repo/plugins/narrated-demo/app/ptbr_show.py Rotas-Final.json 858f36539fa3c14ffa28ba54d04f6e80dd50902b9302b9e519ce6c9c4a9233fd face-onnx phones fixture.png Rotas-Final --runtime $rt --device 1 --posture --visuals 052ccfa1ef9ef074f9676490ab053b378cf89c92398b3a48326be45de2f3fef2 b1bbae7a4448beb33c1d525afb5745eee2a106f7296f526d612771139245bc5c
~~~

## Medições

A direção usa separação de pelo menos 45 quadros entre acentos. O olhar e as sobrancelhas antecipam o pico do busto em sete quadros nos controles. A transferência lateral e a rotação axial usam a profundidade aprendida do volume. A interpolação trilinear única preserva as primeiras 42 linhas antes da inferência. A técnica não constitui reconstrução anatômica calibrada.

O verificador pareado aceita a direção de cadência com e sem postura. As outras combinações foram testadas em memória. Em cada pico, usa uma janela central de 56 × 40 em recortes de 80 × 64 e minimiza o erro absoluto médio em deslocamentos inteiros. Rejeita bordas, empates, baixo contraste e correlação abaixo de 0,75. O recorte direito inicial em (332, 432) teve contraste insuficiente. A borda da mesma lapela em (356, 436) foi usada nos três picos. Os deslocamentos abaixo são estimativas horizontais em pixels do vídeo nativo, positivos para a direita.

| Quadro | Lapela esquerda | Lapela direita | Região nasal |
|---|---:|---:|---:|
| 22 | −9 | −9 | +4 |
| 86 | +5 | +8 | −3 |
| 134 | −9 | −9 | +3 |

O resultado indica movimento relativo de rosto e roupa. Compressão, sombras e dobras podem interferir. S26 e A00 inspecionaram seis pares em Revisao.png. O olhar e as expressões são semelhantes e os deslocamentos do busto são discretos na escala do painel. Não há evidência de preferência humana ou ganho de fluidez. Sem mãos ou braços visíveis.

Ambas as versões do ensaio passaram pela decodificação integral. Fonte de 164 quadros a 30 Hz em 512 × 512. Composição de 327 quadros a 60 Hz em 1920 × 1080. A duração ímpar usa apenas uma cópia do último quadro nativo. Tempo total de 106,76 e 109,06 s respectivamente. Mesmas trilhas fonéticas, alvos labiais e AAC. Deslocamento global estimado zero para áudio e painel pelo [método anterior](CADENCE.md).

S16 mediu as solturas de /p/ nos WAVs por diferenças de 1 ms e inspeção espectral. S26 examinou os recortes Labios.png sem áudio. As três linhas começam nos quadros 22, 75 e 88. As primeiras reaberturas aparecem nas colunas 4, 5 e 5 contando de um, iguais nos dois modos. No segundo caso a coluna 6 é mais clara.

| Palavra | Soltura local em ms | Quadro global | PTS menos soltura em ms |
|---|---:|---:|---:|
| mapa | 841 ± 3 | 25 | −7,7 |
| ponto | 1286 ± 2 | 79 | +14,0 |
| partida | 1711 ± 3 | 92 | +22,3 |

A resolução visual é de 33,3 ms. Os três eventos não demonstram generalização. Whisper Base local em Rotas-ASR.json reconheceu “escolhe” em vez de “escolha”. A legenda do plano foi preservada. Sem escuta humana para atribuir a diferença à voz ou ao reconhecimento.

## Revisão

G01 verificou compatibilidade sem inclinação com a revisão anterior em três controles e a preservação dos alvos labiais nos quatro modos. A00 corrigiu a supressão de um gesto por tomada com âncora única e G01 reconferiu o pico de 0,771875. Após G01 demonstrar que imagens não relacionadas podiam gerar deslocamento aparente, A00 adicionou o controle de correlação e um teste negativo. Sem inferência pelo auditor.

## Entrega e regressão

A00 inspecionou os slides corrigidos e Rotas-Final/Cena.png. A nova geração em 108,36 s preservou PCM, AAC e o hash dos controles reconstruídos (0ee2335fd4e5367fc0cce874b7c4659f92f939c16b0e0b78e0a43902ad84e512). O vídeo facial teve bytes diferentes. A diferença absoluta média nos 164 quadros decodificados em cinza foi 0,84 em 255 e a maior média por quadro foi 0,97. A causa não foi isolada. A00 repetiu observe e patches do verificador sobre a nova entrega, obteve atrasos globais zero, a mesma tabela de deslocamentos e observou as mesmas colunas de reabertura. O comparativo mostra o ensaio original de rosto e busto. Os dados permanecem fora do Git.

| Arquivo | SHA-256 |
|---|---|
| Rotas-Postura/Comparativo.mp4 | fffae07e0b1e1a4db9e4a79d047c8d0464eaa8899dba155fe643d75df7cbf057 |
| Rotas-Postura/host/presenter.mp4 | d4c7d73dd3a3aaca39f987aa5e62b4c28eda8fb870bf3f3b871129d9de83e0f1 |
| Rotas-Final/host/presenter.mp4 | 99924ce9826ee5519b3b335dfab1f3e182d74a4fcaf62c7ec011ba5399e0c7c1 |
| Rotas-Final/delivery/manifest.json | be83af980f928d1283bb7e6d66104847ab9d052a92b83068b3a112e47a91fc0e |
| Rotas-Final/delivery/final.mp4 | b5d64a6e559f176b408704e4d1c56a746a4f85ed5c9796bb93ff999314390a5c |

Na raiz Git, python -B tools/check_inventory.py conferiu 25 registros. python -B plugins/narrated-demo/skills/narrated-demo/scripts/test_pipeline.py passou em 9 testes e o Python do runtime com STUDIO_RUNTIME e -B -m unittest discover -s tests -p 'test_*.py' passou em 84. Sem alterações DMR contra v1.0.0. Sem reinstalação, rollback real ou G02. Próximas verificações de A00 incluem repetibilidade entre inferências e avaliação de fluidez em sequências mais longas.
