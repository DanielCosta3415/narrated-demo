# M8 · Olhar, expressão e respiração na retomada da fala

A00 retomou o checkpoint 38 em 20/12/2026 na revisão f94e220. As 72 evidências do Guardian e seis hashes do ensaio Trilha conferiram. O documento mestre já lido mantém o mesmo SHA-256. A triagem indicou risco baixo. A00 assumiu a implementação Python, sem mudança de interface, serviço ou dependências. Salvou os checkpoints 39 antes da voz, 40 antes do ensaio, 41 após a correção do detector e 42 após as regressões. Este é um experimento com a personagem sintética Dora, sem publicação ou liberação.

## Roteiros e reprodução local

Qwen 0.6B local, referência fictícia aprovada, duas tomadas, ilustrações locais independentes. Os tempos de início e duração na tabela usam 60 Hz.

| Tomada | Texto | Início | Fala + pausa |
|---|---|---:|---:|
| LuzM8-0 | Como preparar uma boa foto? Primeiro, procure uma janela com luz suave. | 0 | 255 + 33 |
| LuzM8-1 | Depois, aproxime a planta da janela. Espere um pouco e faça a primeira foto. | 288 | 298 + 18 |

Na pasta acima do repositório use o [ambiente local](CONTINUATION.md) com o runtime aprovado em $rt. Os hashes são específicos do plano privado, da voz e dos slides deste ensaio. Em outra geração, confira os hashes de origem antes de executar e escolha pastas de saída novas.

~~~powershell
$r = Get-Content $rt -Raw | ConvertFrom-Json
$env:PYTHONPATH = (Resolve-Path ort-dml).Path
& $r.python -B repo/plugins/narrated-demo/app/ptbr_show.py Luz-M8.json 44461670ff409ac46d4cd033c41c18c73150fd721917228ca706c0915403635f face-onnx phones fixture.png Luz-Base --runtime $rt --device 1 --smooth --visuals f38cf1a6dab4bf66d1a513e89dd621375fce0d493fd768f5a0b2f9bc30e53b33 09bbfc5d5d0c76ad0c0c1cc968185ac8c59b3b6f53269f5a6a55e0565b108299
& $r.python -B repo/plugins/narrated-demo/app/ptbr_show.py Luz-M8.json 44461670ff409ac46d4cd033c41c18c73150fd721917228ca706c0915403635f face-onnx phones fixture.png Luz-Pausa --runtime $rt --device 1 --recovery --visuals f38cf1a6dab4bf66d1a513e89dd621375fce0d493fd768f5a0b2f9bc30e53b33 09bbfc5d5d0c76ad0c0c1cc968185ac8c59b3b6f53269f5a6a55e0565b108299
& $r.python -B repo/tools/check_continuity.py Luz-Base Luz-Pausa ce0e1472037541b7588e76ee4f36975199898f86068c32b457aa53b7002c97a1 e3ff33cabdf2548e45ea55804d5ca321f89d90fe85e8154f1844d4f341a207f9 --runtime $rt --recovery
~~~

## Como o gesto funciona

O [modo opcional](../models/PTBR.md) intervém na cadência com postura antes do filtro de continuidade. A detecção usa intervalos entre eventos em uma grade de 3.000 Hz para representar os milissegundos e as posições a 60 Hz sem arredondar o limiar de 420 ms. Verifica a energia suavizada acima de 0,25 nos dois lados. Nos últimos 23 quadros nativos do intervalo, exclui três quadros de cada extremidade e exige energia inferior a 0,18 no interior analisado. A separação entre retomadas é de pelo menos 42 quadros a 30 Hz. Energia suavizada pode deixar passar um transiente isolado de 33 ms. Os limiares são heurísticos.

O gesto combina deslocamento horizontal do olhar, leve giro da cabeça, expansão do busto no volume 3D, elevação defasada dos ombros e acento assimétrico de sobrancelha. A direção depende do sinal da maior excursão de altura nos dez quadros após a pausa. As três retomadas deste exemplo tiveram o mesmo sinal. A direção oposta foi testada com dados sintéticos. Sem controle de braços e mãos.

A00 detectou na primeira reprodução que alterar o parâmetro de olhar da cadência também movia a pálpebra na vertical. A correção atua só no eixo horizontal e atenua o deslocamento durante a piscada. G01 encontrou um caso de âncora sem fala anterior e reconferiu a correção em 150 quadros. Os cinco testes específicos cobrem os limites de tempo, a separação, o silêncio sem retomada, a origem sem fala, o fechamento ocular, modos incompatíveis e recibos inválidos.

## Medições dos controles

A00 reconstruiu os controles dos 302 quadros nativos a partir do PCM e dos eventos. Comparou os pontos dos lábios e o movimento vertical das pálpebras com duas expressões iniciais, uma nula e outra não nula. Não houve diferenças nesses alvos. A tabela indica quando a diferença absoluta de cada controle para a referência atingiu o máximo no entorno de cada retomada. Os números são índices globais a 30 Hz, contados a partir de zero.

| Retomada | Olhar | Centro da sobrancelha | Ombro esquerdo | Ombro direito | Diferença máxima no giro lateral |
|---:|---:|---:|---:|---:|---:|
| 60 | 51 | 58 | 58 | 61 | 0,79° |
| 153 | 144 | 151 | 147 | 151 | 1,58° |
| 232 | 221 | 230 | 226 | 230 | 1,20° |

A segunda diferença temporal RMS aumentou de 0,02599 para 0,03002 na rotação e de 0,00275 para 0,00356 nos ombros. O modo acrescenta movimento. Esses resultados não demonstram maior suavidade nem preferência humana.

Whisper Base local reproduziu o primeiro texto e transcreveu “aproxima” em vez de “aproxime” no segundo. A legenda mantém o roteiro. Uma escuta humana é necessária para separar problema de dicção de erro de reconhecimento.

## Imagens e fala

Os dois vídeos têm 604 quadros a 60 Hz em 1920 × 1080. O rosto nativo tem 512 × 512 a 30 Hz. PCM e pacotes AAC são idênticos nas duas versões. A comparação do PCM com o som decodificado mediu zero amostras de atraso, com correlação de 0,99999. A composição também preservou a posição temporal do painel facial. Essas verificações medem a montagem.

S16 estimou os ataques acústicos dos dois WAV com janelas de 5 e 1 ms, sem consultar alinhamento ou imagem. A margem local estimada foi de ±5 ms. S26 observou as grades Labios.png sem acesso aos tempos ou ao áudio. As janelas escolhidas por A00 começaram nos quadros 9, 57, 74, 154, 186 e 242. Em ambas as grades, as primeiras reaberturas aparentes ocorreram nas colunas 5, 5, 5, 6, 5 e 6. Para a segunda tomada foram descontados 4,8 s da posição global.

| Palavra | Ataque local em ms | Quadro de reabertura | Imagem menos som em ms |
|---|---:|---:|---:|
| preparar, primeiro /p/ | 423 | 13 | +10,3 |
| Primeiro | 2022 | 61 | +11,3 |
| procure | 2588 | 78 ou 79 | +12,0 ou +45,3 |
| Depois | 475 | 159 | +25,0 |
| planta | 1541 | 190 ou 191 | −7,7 ou +25,7 |
| pouco | 3406 | 247 | +27,3 |

Em “procure” e “planta” a primeira fresta é tênue. O quadro seguinte é mais claro. A resolução temporal de 33,3 ms e a seleção dirigida de seis eventos impedem concluir precisão geral. A00 e S26 observaram mudanças discretas nos pares estáticos. S26 apontou dentes pouco definidos e identificação sintética pequena. Não foi observada deformação evidente do rosto ou do busto nas amostras. A fluidez percebida em reprodução contínua e a naturalidade da voz aguardam avaliação humana.

A comparação em 12 quadros usou recortes de 80 × 64 do rosto e do blazer com a função shift de check_cadence.py. No quadro 144, o recorte nasal deslocou-se 4 px à direita e 1 px para cima em relação à referência. O deslocamento vertical do recorte esquerdo do blazer atingiu 7 px nos quadros 228, 230 e 233. O detector de borda registrou saltos entre quadros de 5, 6 e 8 px à esquerda, na gola e à direita na versão nova. A00 conferiu os respectivos pares iniciados em 61, 146 e 63 por correspondência de recortes em (20,374), (210,408) e (410,376) na média dos canais RGB. O deslocamento inteiro foi [0,0] nos três pares. A posição de maior contraste é instável. As regiões não medem anatomia.

## Evidências

O comparativo preserva o áudio. Pausas.mp4 reúne três intervalos em meia velocidade sem áudio, quadros 43–73, 136–166 e 215–245. Ambos foram decodificados por completo com FFmpeg. As mídias ficam fora do Git.

| Arquivo | SHA-256 |
|---|---|
| Luz-Pausa/delivery/manifest.json | e3ff33cabdf2548e45ea55804d5ca321f89d90fe85e8154f1844d4f341a207f9 |
| Luz-Pausa/host/presenter.mp4 | 9825abdb0eeb46915382b420ddbed6f4310cda0d6d27bedbfd2841bc51970c00 |
| Luz-Pausa/delivery/final.mp4 | dc7f165ea74b414a323b37e1fe104e35a003af1fd4b9245f93471ae43507e4d9 |
| Luz-Pausa/Comparativo.mp4 | 7e93bfcf54fdc80e44482f899ffa78f2c1a1015def259b2ca5a79a6bf2edb906 |
| Luz-Pausa/Pausas.mp4 | b7ff62823aabe32f145c04fef33834df754a785ceb0f5fd561567c30c616a087 |
| Luz-qa.json | bdbd87dba04d67f6e777781adbee462a698b12d3a34c5a84fd6898acaa874b8b |
| Luz-ASR.json | 762456bd8e77dc7d9a788e673769113bf581c11af3afaf7ec33e04e66d58e621 |

O runtime com STUDIO_RUNTIME executou -B -m unittest discover -s tests -p 'test_*.py' com 93 testes aprovados. O script plugins/narrated-demo/skills/narrated-demo/scripts/test_pipeline.py passou nos 9 testes. Nenhum arquivo da v1.0.0 removido, alterado ou renomeado. A00 conferiu os 25 registros com python -B tools/check_inventory.py, sem reauditar licenças. Sem reinstalação ou G02. Próximo teste de A00 com mais variedade de direção do olhar e trechos de fala encadeada.
