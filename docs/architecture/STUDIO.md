# Estúdio local · arquitetura e migração

M3-S03, base Git `224dfc6d3d0387213ebd8b486c728681b5411dbe`, 20/12/2026. A00 decide e G01 revisa. O estado observado refere-se à v1. Os contratos v2 abaixo orientam implementação e ensaios. Nenhuma disponibilidade de provedor decorre deste desenho.

Consulte [requisitos e aceite](../requirements/STUDIO.md), [edição](../integrations/EDITING.md) e [voz e avatar](../models/AI.md). Caminhos de aplicação relativos a [plugins/narrated-demo](../../plugins/narrated-demo). Os scripts ficam em [skills/narrated-demo/scripts](../../plugins/narrated-demo/skills/narrated-demo/scripts).

## As-Is · versão 1.0.0

```mermaid
flowchart LR
 A[Autor e Codex] --> P[Plano de ações e roteiro]
 P --> N[runtime.py capture]
 N --> C[capture.mjs e Cutaway]
 C --> B[Chromium via Playwright]
 B --> F[Quadros e timeline de captura]
 F --> L[pipeline.py]
 P --> L
 L --> K[Kokoro ONNX]
 K --> L
 L --> V[FFmpeg e FFprobe]
 V --> D[MP4, legendas, QA, manifesto]
 D --> R[review.py e inspeção humana]
```

1. `plugin.json` aponta para setup. A skill de produção atribui ao agente o roteiro, as evidências e o escopo. `app/configure.py:resolve` cria configuração de tutorial com caminhos do runtime. `app/runtime.py:load` exige Python, Node, FFmpeg, FFprobe, modelo e vozes inclusive para operações que só leem vídeo. `doctor` verifica hashes, versões, imports e Chromium. Executar um comando comum não equivale a repetir o diagnóstico.
2. `capture.mjs` importa `cutaway/capture/record.mjs`. A captura CDP tem cadência variável, posições CSS e expectativas em segundos. `merge_capture.py` remapeia prefixos concluídos e exige mesma geometria. Uma junção temporal aceita ainda requer verificar o estado do aplicativo. O navegador pode acessar a rede normal do software demonstrado.
3. Em `pipeline.py`, `load_config` requer schema 1. `capture` interpreta o campo externo `version` do Cutaway e exige gravação completa. `units` associa índices ordenados, cobertura e fundamentação textual. Um registro de evidência bem formado não comprova persistência no banco. `schedule` chama `synthesize` para cada fala, calcula antecipação, pausas e duração por leitura e áudio. A timeline derivada tem `parts`, `speech` e `captions`. As duas timelines têm semânticas diferentes.
4. `source` ajusta geometria e ponteiro. `render` corta, mantém quadros nas pausas, concatena e mistura voz a 48 kHz. `measure` e normalização antecedem AAC. SRT, VTT e ASS atendem usos distintos. `validate` decodifica, inspeciona PTS, volume e janelas antes de substituir o MP4. `review.py` extrai quadros por unidade e mantém inspeção pendente. Os estados de escuta e aceite permanecem independentes.
5. `cached` verifica assinatura e hash do artefato. A assinatura de áudio inclui perfil, modelo, vozes e texto. A da fonte inclui quadros, geometria, codec, FPS e script. Clips dependem de intervalos e origem. Trocar o ambiente sem trocar a chave de áudio pode reutilizar resultados anteriores. A v2 precisará versionar adaptador e dependências. Há nomes temporários compartilhados na mesma saída. O MP4, QA e manifesto são substituídos em passos separados, com possibilidade de inconsistência após interrupção.
6. `installer/Install.ps1` separa gerações, bloqueia instalação concorrente, verifica downloads diretos e chama diagnóstico antes da ativação. As cópias do instalador no checkout e no plugin devem permanecer coerentes. `installer/Maintain.ps1` valida a geração anterior e permite arquivamento recuperável. O workflow Windows verifica distribuição, pipeline, fixture e rollback. `tools/package_release.py` empacota o Git comprometido, portanto arquivos de desenvolvimento rastreados também entram no ZIP.

Complexidade atual intermediária, criticidade operacional moderada na fixture e alta com identidade ou sistemas reais. Maturidade observada de distribuição v1 com regressão automatizada. Sem dados para estimar vazão, concorrência ou autonomia de modelos v2. Prioridade para um projeto e uma renderização por diretório. Hipótese de uso local supervisionado.

## To-Be · C4 nível 1, contexto

```mermaid
flowchart LR
 U[Autor] --> A[Codex]
 A --> S[Narrated Demo]
 U --> S
 S --> W[Aplicativo autorizado]
 S --> M[Provedores locais opcionais]
 S --> F[Artefatos locais]
 F --> R[Revisor]
 R --> U
```

O Guardian governa a engenharia fora do caminho de execução. O operador mantém aprovação editorial, consentimento, instalação e publicação. Nenhuma nova conta, porta de rede ou infraestrutura compartilhada é requisito do núcleo.

## C4 nível 2 · processos e armazenamento

```mermaid
flowchart TB
 CLI[Skill ou CLI] --> V1[Python v1 e captura Node]
 CLI --> P[Python Studio]
 V1 --> I[(Fontes imutáveis)]
 I --> P
 P --> E[FFmpeg e FFprobe]
 P -. opcional .-> T[Voz local]
 T --> M[(Áudio definitivo)]
 M --> P
 M -. opcional .-> G[Processo de avatar]
 G --> I
 E --> O[(Geração candidata)]
 O --> Q[Validador Python]
 Q --> H[(Geração válida e recibo)]
```

Container significa processo ou armazenamento. Projeto, cenas, edição e QA podem ser módulos da mesma aplicação Python. A primeira fatia usa `app/studio.py` separado dos comandos v1. Ambientes de voz, avatar e edição avançada terão dependências e diagnóstico próprios. GPU em uso exclusivo por etapa até medir folga. Na RTX 4050 Laptop de 6.141 MiB e com cerca de 10 GiB livres, a pilha documentada VoiceStudio + Qwen 1.7B excede o disco observado. O LongCat segue bloqueado até comprovação de viabilidade e termos. Sem previsão de desempenho por extrapolação.

## Sequência-alvo · produção com áudio definitivo

```mermaid
sequenceDiagram
 actor U as Autor
 participant P as Projeto
 participant V as Voz
 participant A as Avatar
 participant R as Render
 participant Q as QA
 U->>P: Roteiro, fontes e permissões
 P->>P: Conferir evidências, recursos e limites
 opt Síntese necessária
 P->>V: Perfil autorizado e texto
 V-->>P: PCM e alinhamento
 end
 P->>P: Fixar áudio, duração e hash
 opt Apresentador solicitado
 P->>A: Referência permitida e áudio fixado
 A-->>P: Vídeo nativo e hash do áudio usado
 end
 P->>R: Cenas, cortes, legendas e áudio
 R-->>Q: Geração candidata
 alt Integridade e relações temporais válidas
 Q-->>P: Recibo associado ao arquivo
 P-->>U: Saída para revisão
 else Falha ou cancelamento
 Q-->>P: Recusa identificada
 P-->>U: Preservar geração anterior
 end
```

## ADRs para decisão de A00

| ADR e alcance | Escolha e contrapartida | Alternativa e teste discriminante |
|---|---|---|
| 01 · F01, F02, F08 · A01, A03, A13, A14 | Isolar schema 2, comandos, saídas e cache. Aceitar duplicação inicial de pequenas validações. Reverter selecionando a v1 intacta. | Ampliar `schedule` reduziria duplicação, mas exigiria fabricar passos Cutaway para slides. Ensaiar slide sem Node ou Kokoro e repetir fixture v1 sem conversão. |
| 02 · F04–F06 · A02, A05, A06, A08, A11 | EDL própria e FFmpeg R14. R03/R04 orientam desenho. PNG rasterizado inicia slides. Manter cortes e PiP independentes de código executável. | Importar editor inteiro traria contratos de FPS, rede e autenticação divergentes. Testar duração, rotação e legendas de um mesmo corte contra oráculo por quadro. Adiar documentos editáveis, Manim e HyperFrames até necessidade e revisão. |
| 03 · F03, F07 · A04, A07, A10 | Preservar R12. Processo sob demanda para modelos incompatíveis. R05 via HTTP loopback somente após autorização e auditoria. Custos de inicialização e arquivos adicionais, com isolamento de dependências. | Biblioteca no núcleo compartilharia falhas nativas e versões de PyTorch/ONNX. Injetar falha de import do modelo opcional e exigir edição local operacional. Comparar CPU/GPU com o protocolo S26. |
| 04 · F05, F08 · A09, A12, A15 | Trabalho sequencial por geração e manifesto local. Um escritor por destino. Versionar a referência ao conjunto aprovado só após verificar todos os membros. | Fila persistente e serviços permanentes adicionam manutenção sem demanda de escala demonstrada. Simular interrupção antes e depois da troca e conferir hashes. Reavaliar se houver contenção medida. |

Arquivos temporários controlados permitem inspeção e retomada. IPC contínuo só se houver exigência medida de prévia interativa. MCP pode expor operações administrativas a agentes no futuro, mas aumenta a superfície de ação e não é transporte para frames. HTTP externo, serviços comerciais e download implícito ficam fora do desenho inicial.

## Contratos de integração propostos

O modelo lógico abaixo delimita as responsabilidades. A implementação de cada fatia deve publicar a lista exata de campos aceitos e rejeitar extensões desconhecidas. Capability ausente bloqueia a operação correspondente.

| Fronteira | Dados e invariantes |
|---|---|
| Projeto | JSON UTF-8, `schema_version` inteiro 2. Identidade de projeto, revisão, fontes relativas à raiz autorizada, cenas ordenadas com identidade estável, perfil de saída e evidência por referência. Rejeitar chaves repetidas, números não finitos, booleanos como contagens e contratos incompatíveis. |
| Tempo | Perfil inicial 60/1 FPS, timebase 1/60 s, intervalos inteiros [início, fim), duração positiva. 800 amostras por quadro a 48.000 Hz mono. WAV definitivo opcional, sem mix implícito do áudio dos vídeos. Fixar política explícita de silêncio em projetos sem voz. Não cortar nem alongar a fala automaticamente. Separar atraso de codec da duração PCM. |
| Cenas | PNG para imagem, slide, diagrama ou cartão de abertura e encerramento. MP4 para vídeo e captura com intervalo de origem válido. Conferir dimensão, rotação, faixa e duração decodificada. PiP exige fonte e retângulo contido no canvas, escala proporcional e duração suficiente. Legenda por intervalo sem sobreposição, UTF-8 literal. |
| Extensões | Captura exige IDs de passos, hashes e cobertura para manter valor de evidência. Avatar exige vínculo ao áudio fixado e autorização. Tela dividida usa duas regiões delimitadas. Animação usa frames indexados ou vídeo pré-renderizado. Transição declara duração, vizinhos e quantidade de quadros compartilhados, sem alterar duração de voz. Importar MP4 existente comprova apenas ingestão. |
| Voz e ASR | Contrato interno v1 com saúde, capacidades, modelos, perfis, síntese, transcrição, alinhamento e cancelamento. Mapear caminhos R05 somente após diagnóstico da versão. Receber segmentos com tempo racional crescente e origem, distinguir tempos estimados de observados. Preservar texto de exibição e pronúncia. |
| Avatar | Contrato interno v1 com referência privada opaca, consentimento vigente, revisão de modelo e adaptador, hash PCM, parâmetros, semente quando disponível, progresso, cancelamento e saída. Confirmar hash e duração. Descartar som produzido pelo modelo na composição e usar mestre verificado. Não assumir canal alfa ou gestos. |
| Artefato e QA | ID, SHA-256, tipo, duração racional, dimensões, FPS original e exportado, codecs, canais, sample rate, proveniência, versões e operações de reamostragem, escala ou interpolação. MP4 H.264/AAC 1920×1080, SRT/VTT, decodificação total, PTS, loudness e revisão humana separada. |

Para FPS fracionário futuro, projetar cada fronteira absoluta racional no relógio de saída, arredondando ao inteiro mais próximo, empate para cima. Aplicar a mesma regra às bordas adjacentes e ao converter para milissegundos. Rejeitar intervalos colapsados. Ensaio aritmético executado com Python `fractions.Fraction(1001,30000)` em 1.000 quadros. Arredondar cada duração antes de somar produz 2.000 quadros a 60 FPS, enquanto a borda final absoluta corresponde a 2.002. O ensaio evidencia deriva de dois quadros. Suporte fracionário de ponta a ponta segue NOT_VERIFIED.

### Falhas, cache e idempotência

Proposta de estados por execução: pendente → validando → executando → verificando → pronta, com saídas terminais falhou ou cancelada. Confirmação editorial separada. Recusar alteração de trabalho em curso. Associar respostas ao ID de execução e à tentativa ativa. Ao cancelar, interromper a árvore controlada, impedir ativação tardia e preservar o último resultado verificado. Definir deadline finito por operação antes de habilitá-la. Inicialmente zero repetições automáticas. Permitir nova tentativa explícita após revisar causa. Timeout, OOM, dependência ausente, licença pendente, mídia inválida e falha de QA têm códigos distintos.

Chave por estágio calculada sobre parâmetros normalizados, dependências, hashes dos insumos, versão de adaptador, modelo, ferramentas e configuração. Registrar dados pessoais apenas em armazenamento privado autorizado. Conferir hash de saída e vigência da permissão em toda reutilização. Mudança de áudio invalida avatar e composição. Nova legenda sem alteração sonora preserva áudio, mas exige novo QA se mudar a produção. Um resultado não determinístico pode ser reaproveitado se identificado e validado, sem prometer reprodução binária da inferência.

## Matriz de confiança e ameaças

Riscos de projeto, sujeitos a teste. A v1 assume configurações confiáveis e `pipeline.execute` não fixa timeout. A saída de erro pode incluir stderr e os manifestos preservam caminhos. Não aplicar esses pressupostos a material pessoal.

| Origem → destino | Risco e precondição | Controle exigido e ensaio |
|---|---|---|
| Página, roteiro ou legenda → agente | Alto se texto conceder autoridade | Tratar como conteúdo. Testar instrução fictícia embutida sem execução ou nova permissão. |
| Arquivo → processo de mídia | Alto se caminhos, protocolos ou filtros vierem do projeto | Impedir escapes, UNC, links e junctions, limitar formatos e recursos, usar argumentos fixos e sem shell, validar contêiner e decodificação. Testar caminho externo, entrada truncada e texto especial. |
| Referência → voz ou avatar | Alto com identidade sem autorização ou retenção indevida | Negar por padrão. Escopo por finalidade, prazo, revogação e descarte autorizado. Raiz privada fora do Git, acesso restrito. Não registrar conteúdo, caminhos pessoais ou identificadores biométricos. Testar revogação inclusive em cache. |
| Adaptador → serviço local | Alto se houver redirecionamento ou primeira execução com download | Fixar loopback, sem proxy e sem redirecionamento, autenticar conforme configuração, negar egressos não aprovados. Simular destino remoto e ausência do modelo antes de enviar mídia. |
| Dependências → runtime | Alto se houver código, pesos ou binários sem origem | Conferir termos, versão e integridade antes da instalação. Não misturar ambientes. Testar hash incorreto preservando a geração ativa. |
| Processo → destino | Médio com falta de espaço, escritor concorrente ou resposta atrasada | Checar orçamento, separar entrada/saída, bloquear conflito, verificar conjunto antes de ativar. Interromper no meio e conferir geração anterior. |

## GAP, migração mista e reversão

1. **M4, M6 e M7.** Produzir uma fixture v1 em diretório próprio. Registrar hashes de MP4, timeline, manifesto e QA. Em outra pasta compor PNG → trecho de vídeo v1 → PNG. Usar áudio mestre explicitamente e conferir recortes. Não confundir legendas queimadas com faixa editável. Validar G01 antes de promover o contrato.
2. **M5 e M8.** Só habilitar provedor com licença e recursos verificados. Congelar o áudio antes do avatar, testar consentimento e sincronização. Avatar e clonagem permanecem condicionados a inferência real autorizada.
3. **M9.** Ensaiar alteração de um único frame e de uma única fala. Conferir invalidação seletiva, amostras, continuidade e associação de QA. Injetar falha em nova geração e verificar que o consumidor ainda lê o conjunto anterior completo.
4. **M10 e M11.** Desativar entrada v2 e selecionar os mesmos caminhos v1. Reexecutar diagnóstico e tutorial, comparar hashes dos originais preservados. Em teste separado de instalação, usar rollback do runtime somente com confirmação e em destino isolado. Falha no diagnóstico anterior deve manter a geração ativa. G02 se houver liberação.

**Evidência S03.** Inspeção local de símbolos, `git status -sb`, `git rev-parse HEAD`, `git diff --exit-code 224dfc6 -- plugins installer tests` e `git ls-files --others --exclude-standard -- plugins installer tests` antes da implementação. Sem diferenças nesses diretórios naquele momento. Controle temporal calculado acima. Migração mista, reversão, ensaios audiovisuais e segurança operacional ainda NOT_VERIFIED por S03. A00 deve correlacionar a revisão efetivamente testada, hashes e contraprovas com os [critérios](../requirements/STUDIO.md). Parecer independente e aceite do consumidor pendentes.
