# M8 · Seis frases com Alex e Dora

A00 retomou o checkpoint 55 em d6022f7, em 20/12/2026. Conferiram as 82 evidências do Guardian, os dez hashes de [Alex](ALEX.md) e o documento mestre já lido. O inventário continua com 25 projetos distintos. O roteamento indicou risco baixo. A00 integrou o adaptador Python, QA implementou a comparação lexical e G01 revisou a alteração. Sem mudança de interface, instalação, publicação ou uso de identidade pessoal. O trabalho permanece experimental.

## Ensaio de dicção

Comparação local dos mesmos dois perfis sintéticos com dois textos, duas tomadas por texto e dois ritmos. O segundo texto é uma aula de 40 palavras em seis frases, com uma ilustração por tomada. As pausas adicionais são de 24 e 18 quadros a 60 Hz.

1. Vamos pintar uma folha. Primeiro, desenhe a forma no papel. Use um lápis bem leve para marcar o contorno.
2. Agora, use um pouco de água no pincel. Pinte a folha com uma camada fina de verde. Espere a tinta secar.

| Texto | Perfil | Divergências a 100% | Divergências a 94% |
|---|---|---:|---:|
| Aquarela, 38 palavras | Alex | 6 | 5 |
| Aquarela, 38 palavras | Dora | 2 | 2 |
| Folha, 40 palavras | Alex | 2 | 2 |
| Folha, 40 palavras | Dora | 2 | 2 |

A primeira versão começava com “Como nasce uma pintura? Primeiro, faça um esboço no papel. Use um lápis bem leve para marcar o contorno.”. Whisper Base transcreveu “bolsos” no lugar de “esboço” com Alex. A reformulação troca tanto o texto quanto as tomadas. Não permite atribuir a diferença ao modelo ou à direção facial. Escolhemos o ritmo de 94% para ambos pela duração extra de articulação. O ajuste isolado de velocidade não reduziu os erros do texto final.

No texto escolhido, o reconhecedor escreveu “desenha” e “espera” em vez de “desenhe” e “espere” nas quatro combinações. A trilha CTC identifica uma única vogal [ɐ] na junção com o artigo “a” nos dois trechos das versões a 94%. A escuta deve verificar a junção em torno de 3,27 e 13,98 s com Alex e 2,81 e 13,49 s com Dora. O WER de 5% mede divergências de palavras sem pontuação nem distinção de caixa e mantendo acentos. Não equivale à taxa de erro de pronúncia.

## Sincronização

S16 examinou apenas os dois WAV a 94%, identificando transientes por energia espectral em janelas de 10 ms e diferenças de amostras em janelas de 1 ms. Valores em ms desde o início do áudio montado. A coluna CTC soma a origem da tomada a 60 Hz ao tempo local da consoante e arredonda ao ms.

| Palavra | Alex acústico | Alex CTC | Dora acústico | Dora CTC |
|---|---:|---:|---:|---:|
| pintar | 681 ± 2 | 672 | 581 ± 5 | 572 |
| pouco | 9274 ± 2 | 9275 | 8531 ± 5 | 8532 |
| pincel | 10068 ± 2 | 10075 | 9453 ± 3 | 9452 |
| Pinte | 11097 ± 14 | 11095 | 10289 ± 2 | 10292 |

As margens indicam incerteza da anotação, sem calibração estatística. Em “Pinte” de Alex o sinal fraco aos 11084 ms e a vogal aos 11109 ms tornam a soltura ambígua. A proximidade entre áudio e CTC não mede o instante visível nos lábios.

## Reprodução privada

Partir da pasta que contém o repositório, os dois planos e os ativos locais aprovados. Usar o runtime e a pasta de DirectML já verificados. As saídas precisam ser novas. O vídeo de cada perfil usa duas tomadas Qwen 0,6B. Na geração de uma nova tomada os hashes precisam ser conferidos novamente.

~~~powershell
$r = Get-Content $rt -Raw | ConvertFrom-Json
$env:PYTHONPATH = (Resolve-Path ort-dml).Path
& $r.python -B repo/plugins/narrated-demo/app/ptbr_show.py FolhaAlex.json 78d9b798180eac1deefda842e08ee3265b31feef969a500cbff54635700cc45b face-onnx phones Alex-sintetico.png FolhaAlex --runtime $rt --device 1 --phrasing --pace 94 --visuals f1162a39c2687827cf22631f0ad67f61371e785fdf5be5c05663c306485cfc5c c6dd02ff59fde32c5499d259c75b989a505dc25511ba2da90331cee413275339
& $r.python -B repo/plugins/narrated-demo/app/ptbr_show.py FolhaDora.json 91883aca78f579f56c33653f765f59589dc8735218d60be4ce19066e4c40f1e8 face-onnx phones fixture.png FolhaDora --runtime $rt --device 1 --phrasing --pace 94 --visuals f1162a39c2687827cf22631f0ad67f61371e785fdf5be5c05663c306485cfc5c c6dd02ff59fde32c5499d259c75b989a505dc25511ba2da90331cee413275339
~~~

Execute os comandos abaixo para cada perfil, com os hashes SHA-256 de plano, transcrição e manifesto conferidos. O ASR foi executado antes da renderização sobre o mesmo PCM montado. A comparação exige igualdade de hash com o WAV da entrega.

~~~powershell
& $r.python -B repo/tools/check_diction.py "$nome.json" $plano $nome "$nome-94.json" $asr
& $r.python -B repo/tools/check_phrasing.py "$nome.json" $nome $manifesto $rt
~~~

O segundo comando verifica o pacote e reconstrói os controles com e sem a opção de fraseado, usando o mesmo áudio e os mesmos eventos. Não renderiza uma segunda referência. As diferenças nos controles não quantificam a percepção de realismo. A comparação audiovisual decodifica o vídeo, confronta o áudio AAC com o mestre e compara o recorte da boca na composição com o rosto nativo.

## Resultados na entrega

| Medida | Alex | Dora |
|---|---:|---:|
| Duração | 15,183 s | 14,900 s |
| Quadros do rosto 512 × 512 a 30 Hz | 456 | 447 |
| Quadros finais 1080p60 | 911 | 894 |
| Terminações detectadas | 6 | 6 |
| Pausas com retomada | 4 | 3 |
| Acentos de fala | 6 | 4 |
| Quadros com reforço de mandíbula, índice inicial zero | 279 e 280 | 257 e 258 |
| Maior alteração de aceno | 0,636° | 0,636° |
| Maior alteração no controle de ombro | 0,052 | 0,136 |
| Maior alteração no controle de inclinação do busto | 0,039 | 0,136 |
| Atraso AAC em amostras | 0 | 0 |
| Deslocamento do painel em quadros a 60 Hz | 0 | 0 |

Nos dois casos a mandíbula só mudou na soltura de “pouco”. Os controles de contato, fechamento e movimento vertical das pálpebras foram preservados na comparação com a direção anterior. O detector de contraste da roupa sugeriu um passo de 8 px na borda direita da Dora entre os quadros 305 e 306. A busca de deslocamento por erro absoluto em um recorte RGB de 80 × 64 px na posição (400, 380), com alcance de ±10 px, encontrou a melhor correspondência em (0, 0). A borda isolada é uma medida instável de movimento.

S26 inspecionou as grades Labios.png sem ouvir o áudio. Cada linha contém oito quadros consecutivos do vídeo nativo. O quinto é o quadro mais próximo do instante acústico anotado por S16. A primeira abertura visível nas quatro palavras da tabela ocorreu nas colunas 5, 6, 6 e 5 com Alex e 5, 6, 5 e 5 com Dora. O critério visual tem incerteza de cerca de um quadro. A primeira linha de ambos só fica inequívoca na coluna 6. O vídeo Folha-Comparacao.mp4 apresenta quatro segundos de cada rosto em meia velocidade, sem som, alinhados em “pouco”. A faixa verde marca a janela da soltura.

As seis amostras de cada rosto mostraram aparência estável e os avisos de origem sintética estavam legíveis nas cenas conferidas. Persistem irregularidades nos dentes em ampliação. A inspeção estática não avalia toda a fluidez. Os gestos se limitam à cabeça e ao busto. A escuta humana, a preferência perceptiva e a estabilidade em vídeos de vários minutos continuam pendentes.

## Testes e revisão

Com `STUDIO_RUNTIME` configurado e sem substituir o caminho dos módulos, `python -B -m unittest discover -s tests -p 'test_*.py'` passou em 112 testes no Python do runtime. O ensaio de áudio usa um tom de 320 Hz para conferir duração e estabilidade de frequência. O comando `python -B plugins/narrated-demo/skills/narrated-demo/scripts/test_pipeline.py` passou em nove testes. A comparação `git diff --diff-filter=DMR v1.0.0` ficou vazia. A tag permanece em 224dfc6d3d0387213ebd8b486c728681b5411dbe. Sem alteração dos arquivos rastreados da v1.

G01 conferiu o alinhamento lexical e apontou problemas com pontuação e associação de perfil. Após a correção, passaram seis casos de pontuação e duas combinações válidas de plano, perfil, retrato e tomada. As outras 14 combinações simuladas foram rejeitadas. A revisão complementar detectou que a comparação de controles com origem zerada poderia ignorar o apagamento da expressão inicial. A00 acrescentou uma segunda origem não nula e um teste que simula a perda de um ponto labial. A suíte completa passou após a correção. A cobertura é local, sem certificação de lançamento.

## SHA-256 dos artefatos locais

Os arquivos ficam fora do Git, na pasta de trabalho que contém `repo`.

~~~text
78d9b798180eac1deefda842e08ee3265b31feef969a500cbff54635700cc45b  FolhaAlex.json
0a2cc4609dc39e3427f96b55044b44c93481286c8c2eefd9de19bafc38b13414  FolhaAlex-94.json
3147d5fd6fd74c75271ac6ce2ec9f924b9b00a994bd7fa9f8c22ecd0654655bd  FolhaAlex/delivery/manifest.json
411af9ba48e791eb1f1d9bf7a5b8af21ba45fd604aa4f8112bbd745334c391fc  FolhaAlex/delivery/final.mp4
c4a0bfa0a6da543d02345d05f991448a539cf1516712a7cd352c1d0319bcd8e0  FolhaAlex/Labios.png
d61b9933402b5972ada5b297f2654f99cf0c2a779620117dc4931dee54b349ba  FolhaAlex-QA.json
2155791dd6776bbc6e6efcef8e33232a511d49e3f3955946c7f546d4ece2ee0c  FolhaAlex-WER.json
91883aca78f579f56c33653f765f59589dc8735218d60be4ce19066e4c40f1e8  FolhaDora.json
7481b9dcc7fbbe47556990f55541c59718094a20fa08f36cd6cc9a640dad0583  FolhaDora-94.json
f759478db8c7a06b15203dc013dc9072fda679f3d294acb8bcedc6984ab7217d  FolhaDora/delivery/manifest.json
da256bbedcc9d09333d3ad0422a62b6d5abe71172e3f59216902dfd9142c3c90  FolhaDora/delivery/final.mp4
efe50f0ad2667c41d998e2a3f2d7f2c5b80553afb587691875fad677a9ebcb85  FolhaDora/Labios.png
a7e9c243050ed7a44effb39b01a66ab9deb247939639f621d65230728b5e0480  FolhaDora-QA.json
4ad88bb8f8beb896c8dca8f314bbfa2d68fb50db9fd6aa475abeecc4eaec95aa  FolhaDora-WER.json
33815c05eee0bfcf79b179aca5a7e966629e99aeb51fa8cdbc5ccd284172d394  Folha-Comparacao.mp4
~~~
