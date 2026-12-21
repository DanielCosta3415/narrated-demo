# M8 · Aula de outono com Dora e Alex

Em 20/12/2026 A00 retomou o checkpoint 61 em 047da99. A árvore estava limpa, com 88 evidências válidas e os 15 hashes de [Folha](PHRASING.md) conferidos. O documento mestre já lido manteve o SHA-256. O roteador indicou risco baixo e triagem genérica. A00 aplicou o escopo já definido pelo usuário, manteve o adaptador Python local e selecionou QA de backend, auditoria independente, qualidade acústica e avaliação visual. Nenhuma mudança na interface, instalação, publicação ou identidade de pessoa real.

## Nova aula

O ensaio anterior tinha 40 palavras, duas cenas e cerca de 15 s por apresentador. O teste inicial usa a mesma aula de 61 palavras para ambos, com três ilustrações e seis tomadas sintéticas inéditas. As pausas explícitas após cada tomada são de 24, 27 e 21 quadros a 60 Hz.

1. Vamos pintar uma folha de outono. Com um lápis bem leve, faça dois traços curvos no papel. Una as pontas.
2. Agora, misture um pouco de amarelo com vermelho. Com o pincel úmido, espalhe essa cor do centro para as bordas.
3. Quando o papel estiver seco, use um pincel fino. Marque cada linha com um tom mais escuro. Pronto! Veja o resultado.

## Direção e dicção

A opção [`--narrative`](../models/PTBR.md) inclui o modo anterior de fraseado. Em cada mudança de cena, o olhar precede a sobrancelha, a rotação da cabeça e a mudança de apoio do busto. Os controles alternam o lado de entrada. Não há gestos com as mãos. A expressão não interpreta o significado do texto.

O filtro de abertura lateral atua só em máximos locais de três quadros dentro da mesma tomada. O limite é 0,12 unidade do controle. A comparação reconstrói a direção anterior e a nova com os mesmos eventos, áudio e retrato. Verifica mandíbula, contato, fechamento, pálpebras e a contribuição do controle lateral à boca. As sequências de controle usam origem nula e uma segunda expressão inicial não nula.

O comparador lexical localiza as divergências de referência pelas âncoras CTC. Na regressão da aula Folha, “desenhe” e “espere” ficaram localizáveis em 2952–3232 e 13615–13955 ms para Alex, 2432–2772 e 13132–13472 ms para Dora. Os valores são posições de eventos no WAV, sem pretensão de delimitar toda a palavra. Não há correção automática do texto nem da legenda.

### Escolha de tomadas

| Ensaio | Palavras | 100% | 97% | 94% | 90% |
|---|---:|---:|---:|---:|---:|
| Alex, versão inicial | 61 | 5 | — | 4 | — |
| Dora, versão inicial | 61 | 7 | 9 | 8 | 8 |
| Dora, revisão | 63 | 2 | — | 3 | — |

Cada célula numérica indica a distância de edição em palavras entre o texto aprovado e o rascunho local Whisper Base. O traço indica uma combinação não avaliada. A comparação preserva acentos. Confusões do reconhecedor, ortografia e segmentação influenciam o resultado. A escolha foi feita pelo menor número de divergências observadas para cada versão.

- Alex a 94% teve quatro edições em 61 palavras (6,56%). O ASR juntou “una as” em “unas” e “pincel úmido” em “pincelúmido”. Os pontos de escuta ficam perto de 6,5 e 11,8 s.
- Dora teve “O nas pontas” e “Vou já o resultado” nas quatro velocidades originais. Foram regravadas a abertura e a conclusão com o texto abaixo, preservando a tomada central. A versão final usa 100% e teve duas edições em 63 palavras (3,17%). O reconhecedor escreveu “o” no lugar de “um” e registrou “húmido” em vez de “úmido”. A troca de texto e de tomada impede atribuir o ganho a uma alteração do modelo de voz.

1. Hoje vamos pintar uma folha com cores quentes. Faça dois traços curvos no papel com um lápis leve. Junte as pontas.
2. Agora, misture um pouco de amarelo com vermelho. Com o pincel úmido, espalhe essa cor do centro para as bordas.
3. Depois de secar, use um pincel fino para desenhar as linhas da folha. Escolha um tom mais escuro. Pronto! Terminamos nossa pintura.

## Verificação acústica e visual

S16 analisou numericamente apenas os WAV antes de conhecer os tempos da trilha ou ver os vídeos. Usou espectros em janelas de 10 ms e energia da segunda diferença em janelas de 1 ms. Os valores em ms são contados desde o início da montagem. A incerteza é uma estimativa de marcação, sem calibração estatística.

| Soltura de /p/ | Alex acústico | Alex CTC | Dora acústico | Dora CTC |
|---|---:|---:|---:|---:|
| pintar | 681 ± 2 | 682 | 877 ± 4 | 872 |
| pouco | 9514 ± 3 | 9505 | 10417 ± 3 | 10405 |
| pincel fino | 18267 ± 2 | 18262 | 18276 ± 2 | 18265 |
| Pronto | 22393 ± 4 | 22402 | 23175 ± 2 | 23185 |

Confiança média em “Pronto” do Alex e “pintar” da Dora. Alta nos outros seis casos. O maior desvio entre as duas estimativas acústicas foi de 12 ms. Esses valores não medem o atraso visual da boca.

S26 avaliou as quatro linhas de cada grade Labios.png sem consultar o áudio. A quinta coluna é o quadro de tempo mais próximo da soltura estimada por S16. A primeira abertura visível nas quatro palavras surgiu nas colunas 6, 6, 5, 5 de Alex e 5, 5, 5, 6 de Dora. Há incerteza de um quadro quando a abertura é muito pequena, especialmente em “Pronto”. Foram inspecionados ainda seis quadros por rosto e a composição da primeira cena. Os nomes e avisos de apresentação sintética estão legíveis. A aparência permanece consistente nas amostras.

## Comparação do filtro e dos gestos

| Medida | Alex | Dora |
|---|---:|---:|
| Duração | 25,117 s | 25,467 s |
| Quadros de rosto 512 × 512 a 30 Hz | 754 | 764 |
| Quadros finais 1080p60 | 1507 | 1528 |
| Picos de abertura lateral suavizados | 32 | 35 |
| Retomadas e acentos de fala | 5 e 10 | 6 e 7 |
| Maior mudança de rotação horizontal | 1,88° | 1,62° |
| Maior mudança de controle do ombro | 0,175 | 0,196 |
| Atraso AAC em amostras | 0 | 0 |
| Atraso do rosto na composição em quadros | 0 | 0 |

O verificador de contraste da roupa indicou um salto de 8 px à direita no quadro 13 da Dora. Uma busca por diferença absoluta média em uma janela RGB de 80 × 64 px em (400,380), com alcance de ±10 px, encontrou melhor correspondência sem deslocamento no quadro seguinte. Não há confirmação de salto anatômico. O comparativo Outono-Gestos.mp4 mostra em meia velocidade as duas transições e a palavra “Pronto”. São três trechos de 60 quadros por perfil, sem áudio, alinhados pelo primeiro evento de cada nova cena e pela soltura estimada de /p/ em “Pronto”.

O ensaio A/B selecionou as quatro maiores reduções isoladas por perfil, com quadros adjacentes iguais entre condições. Renderizou novamente os rostos com os mesmos retratos e modelos, antes da codificação, conferindo pose e expressão fora dos pontos labiais. No recorte RGB de 112 × 66 px em (200,252), a métrica é a média absoluta de duas vezes o quadro central menos os dois vizinhos. Valores menores indicam menor variação local de segunda ordem.

| Perfil | Quadros a partir de zero | Antes | Depois | Redução |
|---|---|---:|---:|---:|
| Alex | 108, 383, 540, 304 | 9,341 | 7,004 | 25,0% |
| Dora | 126, 405, 633, 738 | 7,008 | 4,984 | 28,9% |

Uma segunda execução com a ferramenta de QA reproduziu os índices e a direção da mudança nos oito casos. O desvio máximo entre as métricas individuais foi de 0,0167. A inferência não foi idêntica bit a bit. Estes percentuais dizem respeito aos picos selecionados. S26 não observou diferença nítida de abertura nas imagens estáticas. Os dentes ainda têm contornos irregulares, sobretudo na segunda linha de cada grade A/B. A naturalidade percebida, a escuta humana, a fluidez contínua e a estabilidade em vídeos de vários minutos permanecem sem validação.

## Verificação de software

O checkpoint 62 precedeu a síntese. O 63 registrou o início da validação da direção. QA implementou os testes de picos, contatos, piscadas, cortes, postura e combinações inválidas. G01 identificou a perda de precisão nos cortes contíguos e a incompatibilidade entre palavras estrangeiras e o léxico fonético. Após as correções, confirmou a conversão de 15 a 3600 quadros, a rejeição de sobreposição de um quadro nos cinco casos testados e o tratamento de palavras sem âncora. A00 também corrigiu a lacuna detectada por G01 na verificação da boca em quadros filtrados e incluiu uma regressão que injeta um deslocamento indevido no ponto 17.

A suíte com `STUDIO_RUNTIME` passou em 122 testes com o Python do runtime, usando `-B -m unittest discover -s tests -p 'test_*.py'` na raiz do repositório. Os nove testes de `plugins/narrated-demo/skills/narrated-demo/scripts/test_pipeline.py` passaram. A comparação de arquivos modificados, removidos ou renomeados contra v1.0.0 ficou vazia. O novo modo é opcional.

G01 confirmou a rejeição do deslocamento indevido após o ajuste. Também verificou a seleção dos quatro picos e o recorte com imagens sintéticas de controle. A00 executou as duas inferências comparativas por perfil, conferiu os sete arquivos de cada pacote, o vídeo nativo, o WAV e as trilhas fonéticas. Os relatórios de controle e da codificação coincidiram entre execuções.

## Reprodução privada

Na pasta que contém `repo`, usar o runtime autorizado, o DirectML local, os modelos já verificados, os planos e as tomadas conferidas. Cada renderização exige pasta de saída nova. O ASR usa a cópia local do Whisper Base e o ambiente privado de voz. O hash do WAV montado antes da renderização precisa coincidir com o da entrega. Os rascunhos de ASR e relatórios léxicos podem conter texto privado.

~~~powershell
$r = Get-Content $rt -Raw | ConvertFrom-Json
$env:PYTHONPATH = (Resolve-Path ort-dml).Path
& $r.python -B repo/plugins/narrated-demo/app/ptbr_show.py OutonoAlex.json 292b9a410f987c4c0f8b308f93e9c60b29001139bbcc2ecf19187b840ed9b32c face-onnx phones Alex-sintetico.png OutonoAlex --runtime $rt --device 1 --narrative --pace 94 --visuals 1bb9e214f281dd766d2917a1b701a4e466cdb34fca5a07a798c509afb60a9183 aa8294c101623ef61c7b1c262e0ec09b4dfd3a00c5563e1d4955d96b2d5728a6 bf4e63c894e74e420e9230c09b8c06a43d1133b12c41bce030eee7edd5764a50
& $r.python -B repo/plugins/narrated-demo/app/ptbr_show.py CoresDora.json fc9408eb3256e13c870699f9be08d9c160b28cbeb005c266a544064499eb0ba9 face-onnx phones fixture.png CoresDora --runtime $rt --device 1 --narrative --pace 100 --visuals 1bb9e214f281dd766d2917a1b701a4e466cdb34fca5a07a798c509afb60a9183 aa8294c101623ef61c7b1c262e0ec09b4dfd3a00c5563e1d4955d96b2d5728a6 bf4e63c894e74e420e9230c09b8c06a43d1133b12c41bce030eee7edd5764a50
~~~

Para cada pasta, use o nome e os hashes correspondentes do quadro de evidências. Informe o retrato do mesmo perfil usado na renderização. Sem `--lip-peaks`, o segundo comando dispensa a nova inferência de quadros locais.

~~~powershell
& $r.python -B repo/tools/check_diction.py "$nome.json" $plano $nome $rascunho $asr
& $r.python -B repo/tools/check_phrasing.py "$nome.json" $nome $manifesto $rt --lip-peaks face-onnx $retrato
~~~

## SHA-256 dos arquivos privados fora do Git

~~~text
292b9a410f987c4c0f8b308f93e9c60b29001139bbcc2ecf19187b840ed9b32c  OutonoAlex.json
faa0a4d804aadf7183af3a89abbd91fc42b2d87b2df405d8625ee8f74b0a5cdb  OutonoAlex-94.json
84f89f900e00ba3a0315a8dd8776f0ae5c6589c8f984555f6f8a0bca8a09d870  OutonoAlex/delivery/manifest.json
2989d37047e4e54b0980c786248b28f57d45eb997195657f1e2911067078d826  OutonoAlex/delivery/final.mp4
dd7cb3fbfb7ee6230a0bc55c2fec98faa4c96168a2e7fcead5ab1a0b10e3974c  OutonoAlex/Labios.png
370182f35f640f4c538fa0cff67a06b58d5d825ef871fce5a3b204bf8b7cd3a8  OutonoAlex-QA.json
2e9ea0e66e9d7a98cc815823ce74a13f8f39e378b791c8bde9ef4f235a705dba  OutonoAlex-WER.json
68dd7690ec118b75e067bda909dc7b1d0c8b56adaf5725f9bbd19532b7f10840  OutonoAlex-Repeat.json
7d8d94a59635ff737c6ecb31b8ee6f510ee059085db448551ee1e9fd28888d7c  OutonoAlex-AB.png
b67b3cf3148226c2babd8dcfd3b4774b3b16e110afd917c38b4774377e91de98  OutonoAlex-AB.json
fc9408eb3256e13c870699f9be08d9c160b28cbeb005c266a544064499eb0ba9  CoresDora.json
6cd752bf6797edecfc2fb0629f4ea101e6af5a448f75182375265955788c6dbd  CoresDora-100.json
8441f47a349f74ade74f564286c08a8f45a551c5776f1d4c7c008d84d52d0616  CoresDora/delivery/manifest.json
40e2c5cbfc0ec5e27ccdcf942794bb4facaf83d54cecec9dd161116231545b89  CoresDora/delivery/final.mp4
a341ec25d0f481b906ab09285309d86ffe77642a644896feb09420ed4486a2ff  CoresDora/Labios.png
9c49a1bfa0c5e1851286cec2bb4bb83fc3eb91bd9190354e8db7a26646db7435  CoresDora-QA.json
38c4628c8996e4aad75589594db35a4cebed693844d3bc754f95dc3704e9880b  CoresDora-WER.json
2cc4f542dd4845ac42cbfd9331b10b6e9da0291dbf02aa062c17071ae5176733  CoresDora-Repeat.json
69b56daab1090fe4915d34d8c731f1430592b6f4574ad7cc9e3e29a9abe1f87d  CoresDora-AB.png
2865dd437b465115acdeb452d1df052067d801ecbd715db713a9f31032cf034c  CoresDora-AB.json
1a61fb0bbbd62d81791b3b94a45b7c18b9b9189a5e547b36d4c107b5dea58ec5  Outono-Gestos.mp4
~~~
