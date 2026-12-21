# M8 · Roteiros sintéticos em português brasileiro

## Uso local

O novo comando recebe um plano no formato de voice_show e verifica o texto e os recibos das tomadas. Use uma pasta privada confiável fora do Git, somente material sintético aprovado e o ambiente da [apresentadora neural](NEURAL-FACE.md) com os arquivos [Wav2Vec2](VISEMES.md). Não há novo serviço, download automático ou referência pessoal. Cada plano escolhe um único perfil sintético, `Dora` ou `Alex`. O retrato PNG e todas as tomadas devem corresponder ao mesmo perfil. Consulte o [ensaio de paridade](../testing/ALEX.md) para identificar as referências e reproduzir as duas modalidades com Alex. Os hashes identificam arquivos e não autenticam o fornecedor. Não aceitar planos ou mídias de origem desconhecida.

1. Gere as falas com voice_clone.py e a referência sintética do perfil escolhido conforme [continuação](../testing/CONTINUATION.md). Aprove o texto antes de sintetizar. Use até 160 caracteres por fala, números por extenso, uma a 12 cenas e até 60 segundos no total. Mantenha o texto idêntico ao do recibo, inclusive pontuação e normalização. A saída é experimental e requer escuta.
2. Em um plano novo definir schema_version 1, profile Dora ou Alex e scenes. Para cada cena informar source (nome local de PNG ou MP4), caption, take (pasta da tomada), take_sha256 (SHA-256 do voice.json conferido). start e pause são quadros a 60 Hz. A pausa padrão é 15 quadros. Mantenha os hashes verificados do plano e de cada visual separadamente.
3. Na pasta acima de repo, use o Python do runtime já verificado. O exemplo reproduz a edição com slides específicos para o roteiro. Para novo material substitua os hashes pelos da revisão aprovada. Não reutilize pastas de saída.

~~~powershell
$r = Get-Content $rt -Raw | ConvertFrom-Json
$env:PYTHONPATH = (Resolve-Path ort-dml).Path
$plan = '85936c2c72c014c2544319664118ff5bb45ee5ce823febbd1054ab3584352770'
$open = '508e08aa841f9ba5acb0e75c4490dd38099ed73cabd44b92213de35e1b942b44'
$close = 'd0049e29385027bfdd18b4c7bb4cba549008df6f774bca21c00da5073974fd27'
& $r.python -B repo/plugins/narrated-demo/app/ptbr_show.py BR-edition.json $plan face-onnx phones fixture.png nova-saida --runtime $rt --device 1 --visuals $open $close
if ($LASTEXITCODE) { throw 'Revisar a tomada e o ambiente' }
Get-Content nova-saida/delivery/qa.json
~~~

O processo temporário monta o PCM, calcula a trilha por fala, produz o vídeo base e o rosto e compõe os resultados antes de renomear a pasta. O compositor interno só recebe a saída recém-gerada nesse fluxo. A CLI anterior continua limitada aos recibos dos experimentos que ela reconhece. Para reverter, retome o fluxo anterior em outro diretório. Uma falha abrupta pode deixar arquivos temporários privados.

## Direção dos apresentadores

Sem opção adicional, o comando mantém a direção fonética padrão. Escolha no máximo uma opção e sempre use um diretório novo.

| Opção | Recibo em host/presenter.json | Comportamento |
|---|---|---|
| `--gestures` | ptbr_shoulders_v1 | Alternância de ombros e acentos regulares da [primeira versão](../testing/G01-GESTURES.md) |
| `--cadence` | ptbr_cadence_v1 | Ênfase variável, olhar nas pausas, aceno e movimento bilateral de ombros |
| `--dialogue` | ptbr_dialogue_v1 | Direção por cadência com preparação da pergunta e aceno na retomada da fala |
| `--replies` | ptbr_replies_v1 | Aceno para “Sim” e movimento lateral para “Não” no final da tomada |

A segunda opção usa a energia relativa, a proeminência em torno do pico e o contorno de frequência da fala para ordenar acentos. Dá precedência às perguntas, reserva pelo menos 1,75 s entre acentos comuns e reduz a repetição do lado dominante. O olhar se desloca em lacunas fonéticas de pelo menos 480 ms se a energia suavizada também estiver baixa. A piscada atenua esse deslocamento. A curva atravessa os cortes internos sem reiniciar. O acento breve das sobrancelhas antecede o aceno. O sentido do gesto é uma escolha de direção artística, sem análise semântica ou classificação emocional.

O recibo inclui o hash de cadence.py em cadence_sha256 e o do volume 3D em body_sha256. Os dois modos aplicam o movimento ao busto sintético antes da decodificação. Os controles labiais ficam iguais, mas a pose pode alterar a boca visível. Verifique o vídeo e as legendas antes de aprovar. Para voltar à direção anterior, repita o comando com `--gestures` em outra pasta. Veja o [ensaio de cadência](../testing/CADENCE.md).

### Pergunta e resposta

Para uma fala com pergunta seguida de instrução, mantenha as duas partes na mesma tomada e use apenas `--dialogue`. O comando registra os hashes de dialogue.py, cadence.py e upper_body.py. A referência e a voz devem pertencer ao perfil escolhido. Para repetir sem a camada de diálogo, selecione `--cadence` em outra pasta.

A direção procura uma interrogação alinhada e a próxima palavra da mesma tomada. Entre 180 e 1.250 ms de separação entre âncoras, com energia baixa no interior do intervalo, prepara um movimento assimétrico das sobrancelhas e dos ombros. A energia da retomada modula o aceno. Um intervalo a partir de 430 ms pode receber uma piscada se a região estiver silenciosa e não houver outra piscada próxima. O algoritmo usa pontuação e sinais acústicos. Pode interpretar uma continuação como resposta. Sem transição elegível, a pose segue a cadência anterior.

Veja a [comparação com novos roteiros](../testing/DIALOGUE.md). Os tempos das âncoras incluem parte dos sons vizinhos. Para medir silêncio, examine o PCM separadamente.

### Respostas curtas

Use `--replies` para uma pergunta seguida de espaço e da última palavra “Sim” ou “Não”, com ponto ou exclamação opcionais. A direção usa a legenda conferida com o recibo de voz. Exige uma única interrogação, índices de palavras alinhados e uma transição elegível no modo de diálogo. Não remova o acento de “Não”. Respostas ambíguas, por exemplo “Não agora”, seguem `--dialogue`. A decisão é textual, sem inferência de sentimento ou tradução de outros idiomas.

O novo gesto começa até 180 ms antes da primeira âncora da resposta e termina pelo menos 35 ms antes do fim da tomada. Janelas menores que 360 ms ficam sem o acento adicional. O movimento de base pode continuar no corte. O recibo acrescenta replies_sha256. Para comparar, execute o mesmo projeto com `--dialogue` e `--replies` em diretórios diferentes. Consulte o [ensaio de respostas curtas](../testing/REPLIES.md).

### Postura do busto

Acrescente `--posture` a uma direção existente para transferir o peso do busto e antecipar a mudança de pose com olhar e sobrancelhas. Sozinha, a opção usa `--cadence` como base. A escolha da direção continua exclusiva. Para desativar, remova apenas o modificador e mantenha a direção de base explícita. O recibo registra posture igual a phrase_lean_v1 e posture_sha256. Não reutilize renderizações de outra configuração.

A camada seleciona variações locais de energia e frequência fundamental, separadas por pelo menos 45 quadros nativos. Movimentos do olhar são atenuados ao fechar os olhos. A inclinação altera as coordenadas de amostragem do volume 3D antes do decodificador. O efeito é restrito ao enquadramento do busto. Veja o [ensaio pareado](../testing/POSTURE.md).

## Suavização opcional

Use `--smooth` para suavizar as mudanças de pose e de expressão. A opção inclui `--posture` e aceita a mesma direção de base. Sem uma direção explícita, usa `--cadence`. Para voltar à versão anterior com inclinação, substitua `--smooth` por `--posture`. Use outra pasta de saída. O recibo registra `continuity` como `centered_v1` e inclui `continuity_sha256`.

A 30 Hz, o filtro Hann usa cinco quadros para o centro das sobrancelhas, sete para as extremidades e a rotação da cabeça, onze para ombros, respiração e inclinação. O cálculo usa quadros futuros e repete os valores das bordas. Pode antecipar o início de um gesto ou reduzir um pico breve. A articulação dos lábios e o fechamento das pálpebras mantêm seus controles originais. A projeção na imagem pode mudar quando a cabeça gira. Consulte o [ensaio de continuidade](../testing/CONTINUITY.md).

## Retomada da fala

Use `--recovery` com Dora ou Alex para coordenar o olhar, a sobrancelha e o busto nas pausas. A opção inclui cadência, postura e suavização. Pode ser combinada com `--cadence`, `--posture` e `--smooth`. É incompatível com `--gestures`, `--dialogue` e `--replies`. Para voltar ao movimento de referência, substitua `--recovery` por `--smooth` em uma nova pasta de saída.

O detector busca pelo menos 420 ms entre eventos, baixa energia suavizada perto do fim do intervalo e fala antes e depois. A análise usa a linha do tempo completa, inclusive entre tomadas. A direção do gesto segue a variação de altura da voz logo após a pausa. Os movimentos são gerados a partir da narração e não representam uma medição fisiológica da respiração. No recibo, confira `recovery` igual a `quiet_return_v1` e `recovery_sha256`. A presença do campo identifica o modo solicitado. Um trecho sem pausa elegível mantém a direção suavizada.

Veja o [ensaio com dois roteiros](../testing/PAUSE-MOTION.md) e use `tools/check_continuity.py --recovery` para comparar uma referência suavizada com a nova direção usando os mesmos insumos.

## Ênfase durante a fala

Use `--emphasis` para acrescentar mudanças breves de olhar, sobrancelha, cabeça e ombros durante a fala de Dora ou Alex. A opção inclui `--recovery`, cadência, postura e suavização. Não combine com `--dialogue`, `--gestures` ou `--replies`. A direção usa a energia e a altura da voz. O modelo não interpreta as palavras nem localiza objetos no slide. O recibo registra `emphasis` igual a `speech_focus_v1` e `emphasis_sha256`. Sem picos elegíveis, conserva os movimentos de retomada.

Para comparar, gere em pastas novas uma referência com `--recovery` e outra versão com `--emphasis` usando o mesmo código, plano e arquivos. Passe as pastas e os hashes dos dois manifestos de entrega a `tools/check_continuity.py` com `--emphasis` e `--runtime`. O comparador exige ao menos um destaque. Para desativar apenas essa camada, volte a `--recovery`. Consulte o [ensaio dos pincéis](../testing/SPEECH-FOCUS.md).

## Fraseado e ritmo em PT-BR

Use `--phrasing` para acrescentar à direção `--emphasis` um pequeno aceno e relaxar ombros e inclinação nas terminações declarativas ou exclamativas. A regra usa a pontuação e exige uma pausa de pelo menos 260 ms entre eventos ou o fim da tomada. A abertura da mandíbula pode aumentar nos primeiros 100 ms depois de /p/ ou /b/ seguidos de vogal arredondada na mesma palavra. Ambos os eventos precisam de apoio acústico CTC. O recibo identifica a camada como `sentence_release_v1`. As restrições de combinação são as de `--emphasis`. Para voltar à direção anterior, omita `--phrasing` e use `--emphasis`.

O parâmetro independente `--pace` aceita inteiros de 90 a 100. O padrão 100 conserva o áudio original. Em 94, por exemplo, FFmpeg aplica `atempo=0.94` a cada fala antes da montagem e do alinhamento. As pausas explícitas mantêm sua contagem de quadros. O recibo inclui o percentual e os hashes da ferramenta e do adaptador quando há mudança. Confira a dicção, a duração e os limites da composição após cada ajuste.

Para auditar o áudio, transcreva `speech.wav` com o adaptador local e execute `python -B tools/check_diction.py PLANO SHA_PLANO PASTA_DA_ENTREGA ASR SHA_ASR` indicando a pasta que contém `show.json`. Proteja o resultado como texto privado. O relatório compara palavras com acentos, ignorando caixa e pontuação. A taxa de erros do reconhecedor não comprova a naturalidade da voz. Consulte o [ensaio da folha](../testing/PHRASING.md).

## Narração com várias cenas

Use `--narrative` para incluir o fraseado e preparar a entrada de cada cena a partir da segunda. A primeira âncora fonética de cada tomada orienta um olhar breve, uma mudança assimétrica das sobrancelhas e uma transferência de peso entre os ombros. O lado alterna entre cenas. Não há rastreamento de objetos nem controle dos braços. O filtro reduz os picos locais de abertura lateral em até 0,12 unidade de controle. Exige três amostras consecutivas da mesma tomada sem fechamento ou contato significativo. Não altera o áudio.

O recibo registra `narrative=scene_lead_v1` e o hash do módulo. Para remover apenas essa camada, use `--phrasing` no lugar de `--narrative`. As opções de ritmo e as restrições de combinação são as mesmas. A ferramenta `tools/check_phrasing.py` separa o efeito das duas camadas no relatório. Consulte o [ensaio de outono](../testing/NARRATIVE.md).

Quando há trilha fonética vinculada ao recibo, `tools/check_diction.py` acrescenta `review_points` na ordem das edições, com cena e palavra contadas a partir de um. Os tempos em milissegundos são os extremos das âncoras CTC da palavra de referência no áudio montado. Não delimitam todo o som. Inserções e tokenizações incompatíveis ficam sem localização. Palavras sem âncoras conservam índices e recebem tempos nulos.

## Como interpretar a trilha

Em host/phones.json os tempos estão em ms relativos à tomada. Somar start_frame/60 em segundos à posição local. peaks guarda os picos do classificador. events registra tempo, símbolo acústico, grupo visual, origem e índice de palavra a partir de zero. O alinhamento por programação dinâmica mantém a ordem. ctc preserva uma classe acústica, mapped usa o roteiro e estimated indica uma consoante labial interpolada entre duas âncoras próximas. Há rejeição por divergência elevada, com limiar heurístico sem calibração clínica ou linguística.

A camada de português trata dígrafos, nasalização em coda e formas sucessivas nos ditongos ão e õe. A abertura respeita reduções acústicas como o para /ʊ/. A pontuação da fala orienta sobrancelhas e inclinação da cabeça. A energia orienta acenos e pausas longas podem receber piscadas. O modelo não infere emoção ou intenção. Sotaques, nomes próprios, palavras estrangeiras e números não normalizados podem exigir outra tomada. A direção não exige editar tempos no código. Veja a [avaliação e os limites](../testing/G01-PTBR.md).
