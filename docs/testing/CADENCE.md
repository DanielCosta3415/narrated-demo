# M8 · Cadência e movimento do busto

## Escopo e reprodução

Base c1c466b, branch codex/studio-v2. A00 retomou o checkpoint 15 do Guardian 2.3.0 sem divergências nas 55 evidências. Os hashes dos cinco artefatos de [Gestos](G01-GESTURES.md), do recibo e do vídeo Studio-2-Demo conferiram. Checkpoint 16 antes do controle e 17 antes da geração candidata. Inventário R01–R25 conferido estruturalmente, sem nova auditoria externa de pesos ou licenças.

O roteador sugeriu S08. A00 assumiu a alteração Python local e seus testes. Sem interface web, serviço, dependência nova ou mudança do modelo. G01 ficou separado da implementação. Escopo experimental A07/A08, sem distribuição ou G02. O [modo de execução](../models/PTBR.md) anterior fica disponível. A opção nova atua entre a coreografia PT-BR e a síntese facial. A rotação da cabeça e as mudanças no volume dos ombros afetam o resultado decodificado mesmo com os mesmos alvos de boca.

Usamos a montagem de três cenas de [Studio-2-Demo](CONTINUATION.md). É uma amostra diferente da usada em Gestos, com duas lâminas e uma captura, sem ponto de interrogação. Foi inspecionada durante o ajuste das curvas e não constitui um teste cego de generalização. Apenas a Dora sintética local. Os nomes abaixo identificam pastas privadas fora do Git. As mídias e os pesos não acompanham o código.

Com o runtime previamente aprovado em $rt, Python 3.12 e os modelos verificados, a partir da pasta acima de repo, em sessão isolada, usar destinos inexistentes. Reproduzir primeiro o controle com a base c1c466b e depois o candidato com a implementação local. Os hashes de um novo render devem ser conferidos separadamente.

~~~powershell
$r = Get-Content $rt -Raw | ConvertFrom-Json
$env:PYTHONPATH = (Resolve-Path ort-dml).Path
$plan = '8f56431ac2a42f04ea4dcd143d161edff3b009a9f841d7065c1f58527fe07e9a'
$slides = @('97b5fc2e51ef4238407914a9140e00082ba1952502ff661895ae40f1b73b5be9',
            '71797fb9d672f7321fb81826f9c077b0d8b03ca25a2f4cd0bf09031edd18b604',
            '9420ceedaf447a81d6cb279602bb5576ac5f91da096f3fef632d200476c5aa6f')
& $r.python -B repo/plugins/narrated-demo/app/ptbr_show.py episode.json $plan face-onnx phones fixture.png Dora-Controle --runtime $rt --device 1 --gestures --visuals @slides
& $r.python -B repo/plugins/narrated-demo/app/ptbr_show.py episode.json $plan face-onnx phones fixture.png Dora-Cadencia --runtime $rt --device 1 --cadence --visuals @slides
~~~

## Evidências locais de 20/12/2026

~~~powershell
& $r.python -B repo/tools/check_cadence.py Dora-Controle Dora-Cadencia 25bf37b4e0b8f59a577373d8e5c894861110ea9a10c451e3dc11d82c58752f7c bb90478e1480aa3570ea8dcf88771723e102a3abb37aa9cb9e3800aed7e56b1a --runtime $rt
~~~

| Medida | Controle | Cadência |
|---|---|---|
| Tempo total em segundos | 323,19 | 325,31 |
| Picos do controle adicional de sobrancelha | 8 de 0,455 | 7 entre 0,459 e 0,753 |
| Amplitude do contorno esquerdo, direito e gola, em pixels | 12 / 10 / 7 | 9 / 10 / 3 |
| Maior salto entre quadros nas mesmas faixas | 3 / 6 / 5 | 3 / 6 / 2 |
| Deslocamento global do painel a 60 Hz | 0 | 0 |
| Deslocamento global do áudio em amostras | 0 | 0 |
| Correlação de áudio | 0,99999 | 0,99999 |

As duas entregas de 17,6 s passaram pela decodificação integral, H.264 1920 × 1080 a 60 Hz, 1.056 quadros. Cada painel tem origem em 528 quadros 512 × 512 a 30 Hz. AAC idêntico por hash de pacotes. Alvos labiais 14, 17, 19 e 20 idênticos nos 528 controles. Uma amostra da RTX 4050 durante o controle registrou 1.310 MiB globais. Pico exclusivo e comparação de memória não verificados.

| Arquivo | SHA-256 |
|---|---|
| Dora-Controle/delivery/final.mp4 | b0245612388f4370fa407ace17260ec3c00831e351bafe202aba46789c31e304 |
| Dora-Cadencia/delivery/final.mp4 | 8b3c818c4c13610a5a353e0a56efb3d193827ba11045c4eb7f63be246293aebd |
| Dora-Cadencia/host/presenter.mp4 | cf40e1668cc0e07e888d1bf6d4e48ea77139913706587ce3a7524caf82db77c0 |
| Dora-Cadencia/Comparativo.mp4 | 226e3e611866ef9e8a96048ba0b48ee93a595691d1765abb6a9eea5dce047ba7 |

O comparativo H.264 de 1088 × 648 foi decodificado integralmente com FFmpeg, 528 quadros com áudio da entrega. Controle à esquerda. A00 e S26 inspecionaram Revisao.png, Olhos.png e Cena.png. Nos quadros 167 e 373 há discreta elevação das sobrancelhas e maior abertura ocular à direita. No 215 as duas versões fecham os olhos. Contorno facial, cabelo e roupa permanecem coerentes nos seis pares. Os ombros são pouco perceptíveis no painel de 448 pixels. Fluidez contínua, preferência humana, escuta e precisão de solturas individuais nesta fala seguem NOT_VERIFIED. Próximo passo de A00 em M8 é reservar um novo roteiro com perguntas, mudanças de ritmo e pausas curtas para avaliação independente antes de ajustar curvas. Mãos e braços fora do enquadramento.

## Revisão G01 e regressão

G01 reproduziu um avanço de um quadro a 60 Hz invisível ao comparar somente os pares. A00 passou a medir as duas fases do painel no novo verificador. G01 também demonstrou perda de uma pausa de 480 ms por arredondamento. A00 passou a comparar na grade comum de 3.000 Hz. G01 confirmou em memória os deslocamentos −1, 0 e +1 em seis durações, os limites de 479, 480 e 481 ms em dez posições e a igualdade dos controles nesta amostra. G01 não executou inferência. Aceite por A00 limitado a este ensaio.

O vídeo foi gerado com cadence.py de SHA-256 37a8f025437caf118461bba3bee022dca9b4796e34ac9f07f2410f73a245ef38. Depois da correção do limiar o digest é 5e47938c656f2456b3c46ef59137d07c2382e33eb0a9abcd86d4455f31dfba06. A00 repetiu a coreografia sobre o mesmo PCM e trilha. Os 528 vetores em float64 little-endian foram idênticos antes e depois, SHA-256 f743461046e3bda94a1a572fee0baa9e1ebbba06678e7efbae74ee021ee41fa4. Sem segunda inferência após a correção.

Na raiz Git, python -B tools/check_inventory.py conferiu 25 registros. python -B plugins/narrated-demo/skills/narrated-demo/scripts/test_pipeline.py passou nos 9 testes. Python do runtime com STUDIO_RUNTIME e sem o PYTHONPATH DirectML, -B -m unittest discover -s tests -p 'test_*.py' passou nos 67 testes. git diff --check sem erros e git diff --diff-filter=DMR v1.0.0 sem alterações nos arquivos originais. Sem reinstalar a v1, testar rollback real ou publicar.

## Interpretação

O verificador exige dois digests confiáveis de delivery/manifest.json, na ordem correta. Confere os sete arquivos listados, recibo do apresentador, vídeo nativo, áudio PCM, trilha fonética e a mesma origem Studio. A comparação local requer os mesmos arquivos e ferramentas. A assinatura de um manifesto por hash não autentica seu autor.

A correlação do PCM com o AAC decodificado mede deslocamento global. A diferença absoluta média da região da boca compara o quadro nativo reduzido com suas duas cópias na composição, buscando defasagens de até seis quadros em cada sentido e rejeitando extremos e empates. A janela ignora as seis posições em cada borda. O resultado não mede a precisão de cada fonema. A faixa e o maior passo do contorno da roupa em pixels usam o estimador de [Gestos](G01-GESTURES.md). Cabelo, cor, pose e compressão interferem. A análise dos controles reconstrói a direção com o código atual, sem repetir inferência.
