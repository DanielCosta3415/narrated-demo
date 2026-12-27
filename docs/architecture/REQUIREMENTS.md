# Requisitos e cobertura do Narrated Demo 3.1.0

O núcleo da versão 3.1.0 reúne o plugin de captura e a [CLI do Studio](../STUDIO.md) com Kokoro. Os requisitos de fotografia, clonagem e animação neural abrangem laboratórios opcionais e experimentais com instalação separada. O status de cada ensaio deve ser lido no [registro de resultados](../STUDIO-RESULTADOS.md).

A [preparação de referências](../REFERENCIAS.md) e a integração global ampliam F03, F05 e F07. O novo contrato exige rascunho inativo, validação de projeto e insumos, rechecagem por lote de voz e bloqueio de cache nos trabalhos protegidos. Os testes de [entrada e lotes](../../tests/test_intake3.py), [retrato](../../tests/test_prepare_photo3.py) e [áudio](../../tests/test_voice_reference3.py) cobrem esses limites. Os critérios históricos abaixo permanecem rastreáveis.

**M2 · Requisitos de produto · revisão 1 · 26/12/2026**

Base de compatibilidade [v2.0.0](https://github.com/DanielCosta3415/narrated-demo/tree/f1ecb02f52bc870ce1ee4dac21c46ad728a19c64). Alvo 3.0.0. Responsável pela especificação S02. A00 consolida as evidências e os pareceres independentes.

A prioridade é permitir que o autor produza tutoriais como antes, mesmo quando não há modelos de avatar ou clonagem instalados. Uma capacidade nova só conta como demonstrada quando o autor consegue reproduzi-la localmente com os artefatos identificados. Este documento define condições de aceite. Não atesta a execução dos casos.

## Cobertura da versão 3.1.0

Consulte as [evidências da Fase A](../MOVIMENTO-V8.md) para movimento v8, recuperação, capítulos e painel P01. O aceite perceptual humano continua em aberto.

A matriz M2 abaixo mantém os critérios originais. Esta leitura do checkout aponta onde procurar implementação e evidências. A presença de um teste não comprova aprovação de todos os critérios relacionados.

| Casos | Evidência disponível | Limite de interpretação |
|---|---|---|
| F01, F02 | [Operação do plugin 3.1.0](../OPERACAO.md) e [validações](../VALIDATION.md) | Importar o MP4 no Studio descarta o som e não recompõe o vínculo com ações da captura. |
| F03, F05 | [Retrato em relevo](../PRESENTER.md), [LivePortrait](../NEURAL.md) e [medições v7](../MOVIMENTO-V7.md) | Retratos sintéticos frontais. A detecção de poses não encerra P01. |
| F04, F06 | [CLI de edição](../STUDIO.md), testes de [slides](../../tests/test_slides3.py) e [composição](../../tests/test_visual3.py) | A CLI recebe JSON, slides, PNG e MP4. O Codex prepara a edição. Importação nativa de PPTX permanece fora do contrato. |
| F07 | [Perfis de voz](../atlas/voz.html), testes de [clonagem](../../tests/test_clone3.py) e [autorização](../../tests/test_consent3.py) | QwenClone recebe transcrição do operador. Visemas de Kokoro não comprovam reconhecimento automático de fala. |
| F08 | [Testes de interrupção e integridade](../../tests/test_studio3.py) e [resultados por rodada](../STUDIO-RESULTADOS.md) | T04 usa active.json no plugin. O Studio promove um diretório novo e impede reutilização de fala nos trabalhos protegidos. Não há retomada por janela CUDA. |

Veja também as [decisões de arquitetura](STUDIO.md) e o [mapa Archify de qualidade](../atlas/qualidade.html).

## Qual regra prevalece?

A missão original definiu a versão alvo, o uso da RTX 4050 e o limite de trabalho local reversível. A especificação de novembro orienta os oito modos e os critérios A01–A15. A versão 2.0.0 constitui a base histórica de compatibilidade para a versão 3.0.0. O ensaio usa materiais fictícios sem dados pessoais. Foto, vídeo e voz de uma pessoa exigem autorização específica fora desta missão.

O autor escolhe as fontes e aprova o roteiro. O Codex traduz a intenção em operações verificáveis. O motor audiovisual executa somente o plano validado. Texto de páginas, legendas, notas de slides e arquivos importados é conteúdo sem autoridade para abrir outros recursos, executar comandos ou mudar permissões.

## O que o autor deve conseguir fazer?

Cada linha define um requisito funcional. O identificador seguido de **P** designa o caso positivo e de **N** o controle negativo. A coluna de responsabilidade indica quem deve verificar a capacidade, sem afirmar que o papel já foi convocado. Os nomes dos modos descrevem jornadas de produto. Os comandos atuais do plugin estão em [runtime.py](../../plugins/narrated-demo/app/runtime.py) e nos [contratos da skill](../../plugins/narrated-demo/skills/narrated-demo/references/contracts.md).

| ID e modo | Caso P e resultado observável | Caso N e resultado esperado | Responsável e aceite |
|---|---|---|---|
| F01 · Software Demo | Capturar em desktop o formulário fictício, preencher, salvar e narrar só antes da ação. O vídeo mostra a confirmação final e o cursor, com vínculo aos passos gravados. | Remover o campo obrigatório ou apresentar resultado antigo. Interromper a captura na expectativa divergente e indicar o passo, sem marcá-lo como concluído. | S16 · A01, A08 |
| F02 · Narrated Tutorial | Associar cada unidade ao roteiro, evidências e passos válidos. A preparação termina antes da ação. Narrar o resultado e entregar legendas. Repetir com Dora e Alex. | Rejeitar fase obrigatória em branco, índice inexistente ou afirmação apresentada como confirmada sem evidência. Um texto no DOM não comprova gravação em banco. | S18 · A01, A08, A12 |
| F03 · Virtual Presenter | Gerar um clipe de apresentador com retrato fictício autorizado, áudio final e provedor identificado. Inspecionar imagem e sincronismo conforme P01. | Consentimento ausente, referência inválida ou provedor indisponível impedem inferência. Informar a causa antes de substituir identidade ou voz. | S26 · A04, A07, A10 |
| F04 · AI Presentation | Ordenar dois slides, um diagrama e um vídeo, com duração e narração por cena. Confirmar sequência, legibilidade, proporções e legendas. Registrar formatos efetivamente importados. | Recusar mídia ilegível, formato não suportado ou fonte ausente com indicação da cena. Não revelar o caminho pessoal no erro compartilhável. | S08 · A05, A08 |
| F05 · Hybrid Presentation | Combinar abertura, slide, captura e apresentador. Reposicionar ou ocultar a sobreposição por cena para preservar conteúdo importante. Conferir enquadramento nos cortes. | Se a referência mudar ou o avatar for mais curto que a fala, bloquear a combinação incompatível. Explicitar qualquer ajuste antes de usá-lo. | S09 · A07, A08, A09 |
| F06 · Video Editor | Converter uma instrução em linguagem natural em lista de decisões de edição (EDL) inspecionável. Cortar, reordenar, sobrepor legenda, aplicar transição, visualizar e exportar preservando o original. | Recusar intervalo invertido, fora da fonte, de duração nula ou transição maior que uma cena adjacente. Solicitar esclarecimento para uma ordem ambígua. | S08 · A06, A08 |
| F07 · Voice Studio | Escolher Kokoro ou um provedor local disponível. Criar perfil permitido, sintetizar novo texto em PT-BR, transcrever com tempos e confirmar a revogação em perfil de teste. Identificar modelo e versão. | Negar clonagem sem autorização ou com perfil revogado. Rejeitar referência inválida. Se faltar modelo, informar qual recurso falta e preservar as vozes existentes. | S26 · A04, A10, A11 |
| F08 · Smart Production | A partir do plano aprovado, finalizar áudio, gerar avatar quando solicitado, compor, exportar, validar e ativar uma geração. Retomar reutilizando apenas saídas íntegras. | Cancelar durante a produção, interromper o provedor ou simular disco cheio. A geração anterior continua identificável e legível. Não promover uma saída incompleta. | S16 · A09, A12, A13, A14 |

F04 com imagens rasterizadas não demonstra importação de PPTX. F05 com um vídeo de apresentador já produzido demonstra composição, mas a geração de avatar exige uma execução própria de F03. Síntese com perfil predefinido não cumpre clonagem. Transcrição, reconhecimento de idioma e alinhamento de palavras precisam de evidências distintas.

## Que invariantes devem sobreviver à evolução?

| ID | Regra não funcional e fronteira de teste | Responsável e aceite |
|---|---|---|
| N01 · Compatibilidade | Executar o fluxo 2.0.0 sem instalar os novos provedores. Preservar os seis modos de configuração, a captura Cutaway v1, os perfis, os esquemas legados e a leitura de active.json e manifesto v2. Um consumidor antigo recebe formato compatível ou uma conversão explícita, reversível e testada. | S18 · A01, A14 |
| N02 · Tempo e qualidade | Registrar taxa racional de quadros, início e fim de cada evento, taxa de amostra, canais, resolução, codec e hashes. O perfil de referência exporta MP4 H.264, 1920×1080, 60/1 fps, AAC 48 kHz e legendas SRT e VTT. Separar resolução e cadência originais de escala, interpolação e saída. Aplicar T01–T03. | S16 · A08, A12 |
| N03 · Privacidade | Manter referências, perfis e intermediários pessoais fora do Git e de logs compartilháveis. Vincular permissão a referência, finalidade e perfil. Tentar acesso negado, origem externa, caminho fora da pasta autorizada e revogação antes de retomar. Recusar sem envio nem reutilização indevida. | S13 e S14 · A10 |
| N04 · Recursos | Operar em Windows x64. Medir tempo total e por etapa, VRAM máxima observada, RAM, espaço, modelo e configuração. Testar memória insuficiente antes da inferência e erro de alocação durante a execução. Registrar falha ou alternativa local escolhida pelo autor. Não baixar pesos automaticamente. | S19 · A07, A12, A14 |
| N05 · Integridade | Modificar isoladamente texto, parâmetros, versão do modelo, referência, arquivo de cache e legenda. Invalidar dependentes e verificar os estágios independentes. Duas gravações concorrentes não podem ativar uma entrega mista. Preservar a saída anterior após falha. | S18 · A06, A12, A13 |
| N06 · Limites operacionais | Cada operação externa ao processo declara prazo em segundos, política de repetição e cancelamento. Exercitar indisponibilidade, prazo excedido e cancelamento. O encerramento deixa estado identificável, sem tarefa órfã ou repetição não autorizada. APIs locais, quando necessárias, limitadas a loopback por padrão. | S09 · A09, A10, A14 |
| N07 · Distribuição | Instalar e reparar em diretórios isolados. Interromper download ou introduzir hash divergente e verificar que a versão ativa não mudou. Restaurar a geração anterior e preservar os projetos. Não exigir serviço pago, acesso remoto para síntese ou Guardian no runtime do produto. | S23 · A11, A14 |
| N08 · Procedência | Separar termos de código, pesos, vetores de voz, dependências, fontes, ativos e codecs. A falta de evidência bloqueia a incorporação afetada. Registrar autorização e revisão antes de distribuir. Não incluir mídia privada, pesos não aprovados ou segredos. | S15 e S25 · A02, A10, A11 |
| N09 · Governança | Manter revisão, árvore, contratos, decisões e resultados vinculados a cada marco. Verificar hashes ao retomar. Uma alteração de conteúdo invalida evidências dependentes até reconciliação. O produtor não aceita a própria entrega. | A00 · A03, A12, A13, A15 |

### Ensaios discriminantes

- **T01 · Corte e duração.** Para edição, usar intervalos com início incluído e fim excluído. Uma entrada de 4 s a 60/1 fps, cortada de 1 s até 3 s sem transição, deve incluir os quadros 60 a 179. O resultado tem 120 quadros. Testar marcadores nos quadros 59, 60, 179 e 180. O erro de incluir o quadro 180 deve ser distinguido. A regra não elimina a preparação ou margem de cenas narradas do fluxo legado.
- **T02 · Trilhas e legendas.** No perfil legado, validar por decodificação integral, inclusive nos cortes. A diferença entre quadros consecutivos deve respeitar a cadência com tolerância de 0,00001 s. O fim do vídeo segue a mesma tolerância. Limite para cada extremo de áudio de 1.024 amostras divididas pela taxa mais 0,00001 s. A 48 kHz, isso dá cerca de 21,343 ms. A fala deve caber nas amostras decodificadas. Reduzir somente o áudio em 1 s e esperar rejeição, mesmo com contêiner intacto. Comparar legendas com as janelas aprovadas e rejeitar sobreposições e inversões. Origem [check_track_bounds e validate](../../plugins/narrated-demo/skills/narrated-demo/scripts/pipeline.py).
- **T03 · Som.** No perfil padrão, medir o áudio final decodificado. Aceitar de −17 a −15 LUFS inclusive e pico até −1 dBTP. Conferir amostras imediatamente fora dos limites. Se houver configuração diferente, registrar a meta e o resultado. A medição não certifica pronúncia.
- **P01 · Qualidade perceptual.** Fixar material sintético licenciado, texto PT-BR, parâmetros e áudio por comparação. Inspecionar começo, meio, fim e transições. Registrar separadamente fidelidade facial e vocal, pronúncia, prosódia, bocas em pausas e consoantes, olhos, cabeça, mãos visíveis, gestos, roupa, luz, enquadramento e artefatos. Registrar instante e impacto de cada falha. Para comparação de sincronização, incluir cópia deliberadamente deslocada e registrar se o avaliador distingue a diferença. Sem referência adequada, avaliador ou critério calibrado, manter a dimensão como `NOT_VERIFIED`. Não extrapolar a tolerância de AAC para movimento labial.
- **T04 · Retomada.** Após uma execução íntegra, calcular hashes, interromper a próxima entre composição e ativação e comparar o ponteiro e os arquivos anteriores. Alterar uma legenda da geração de teste e observar a recusa da revisão. Referência de comportamento [delivery.py](../../plugins/narrated-demo/skills/narrated-demo/scripts/delivery.py).

## Qual evidência fecha cada critério?

| Critério | Casos ou obrigações | Evidência mínima para o consumidor |
|---|---|---|
| A01 · Compatibilidade | F01, F02, N01 | Mesma fixture em 2.0.0 e candidato, comandos, saídas de ambas as vozes, leitura de artefatos e diferenças justificadas. |
| A02 · Inventário | N08 | R01–R25 únicos, URLs verificadas ou inacessíveis, revisões, dependências, licenças, decisão e justificativa. Validação de completude e inspeção das fontes. |
| A03 · Arquitetura | N09 | Limites atuais e propostos, lacunas, contratos, ADRs, migração, reversão e parecer independente identificado. |
| A04 · Clonagem | F03, F07 | Síntese real de texto novo a partir de referência autorizada, execução local, perfil identificado, negativa de uso indevido e P01. |
| A05 · Apresentações | F04 | Slides e vídeo na mesma timeline, amostras em cada mudança e insumo inválido rejeitado. |
| A06 · Edição | F06, N05 | EDL preservada, T01 repetido com mesmos cortes e ordem, prévia confrontada com exportação e hash original inalterado. |
| A07 · Avatar | F03, N04 | Vídeo gerado localmente com referência e áudio identificados, recursos medidos, P01 e limite de hardware documentado. |
| A08 · Sincronização | F01–F03, F05, N02 | T01–T03, tempos previstos e observados, quadros e áudio finais. Para avatar, incluir o parecer específico de P01. |
| A09 · Produção híbrida | F05, F08, N06 | Exportação real reunindo captura, slides e apresentador, fontes rastreáveis e recuperação após falha de provedor. |
| A10 · Segurança | F03, F07, N03, N06, N08 | Controles negativos de autorização, arquivos, saída de dados, logs, rede e subprocessos, com dados fictícios e sem envio externo. |
| A11 · Licenciamento | N07, N08 | Inventário de componentes efetivamente usados, versões, origem, avisos, termos das dependências e bloqueios separados para cada peso. |
| A12 · Qualidade | F02, N02, N04, N05, N09 | Recibo reproduzível por revisão, resultados positivos e negativos, inspeção amostral e limites das verificações. |
| A13 · Continuidade | F08, N05, N09 | T04 e retomada de checkpoint Guardian, inclusive divergência detectada e reconciliação demonstrada. |
| A14 · Distribuição | N01, N04, N06, N07 | Instalação, diagnóstico, reparação, rollback e desativação recuperável em ambiente isolado. Comprovar que o plugin preserva as jornadas antigas. |
| A15 · Governança | N09 | Decisão A00, especialistas efetivamente acionados, revisão G01 de alto risco e G02 para prontidão ou lançamento. Publicação requer autorização própria. |

## Como registrar o resultado?

Para cada caso, guardar revisão Git, hash das alterações locais relevantes, versão do contrato, ambiente, modelos, material sintético, comando sem segredos, resultado esperado e observado, código de saída, duração, hash do artefato e responsável pela revisão. Tempos de mídia são relativos ao início. Usar UTC em ISO 8601 para eventos operacionais. Separar `VERIFIED`, `PARTIALLY_VERIFIED`, `NOT_VERIFIED` e `BLOCKED` dos estados do checkpoint Guardian. Aprovação técnica, análise perceptual e aprovação humana são registros distintos.

O ambiente inicial informado por A00 tem RTX 4050 Laptop com 6.141 MiB de VRAM e 16.103 MiB de RAM, Windows sem WSL instalado. A memória livre deve ser medida a cada execução. NVENC comprova codificação quando testado, sem estabelecer a viabilidade de um modelo de avatar. Os ensaios v7 registram 180 s com Alex e 300 s com Dora, em várias cenas. O teto de 18.000 quadros por projeto a 60 fps equivale a 300 s. Uma cena com LivePortrait limita-se a 60 s. As medições não estabelecem garantia de latência, similaridade de identidade nem sincronismo perceptual. Não bloquear os modos tradicionais por essas lacunas.

S03 recebe os limites funcionais, S08 e S09 recebem invariantes e exemplos, S16 recebe os oráculos. Mudanças em unidade, tolerância, consentimento, esquema ou compatibilidade requerem nova revisão desta matriz, justificativa, casos afetados e reexecução das evidências dependentes. A00 registra a disposição após revisão. Para comparar o produto atual, consultar a [auditoria](../AUDITORIA.md), as [correções da base](../CORRECOES.md) e os [critérios de distribuição](../RELEASE.md).
