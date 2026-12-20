# Narrated Demo 2.0 · requisitos e aceite, revisão 1

Proposta de S02 para decisão de A00. Origem no documento mestre, §§ 1, 7–19 e 21–25, SHA-256 `3a30ce2c8160fe527caa91f91496191db53b6ea31c35753d4258c549499cc06c`. Base Git `224dfc6d3d0387213ebd8b486c728681b5411dbe`. Os casos abaixo especificam o que demonstrar. A execução e o aceite exigem registros separados. Todos os responsáveis abaixo são papéis propostos, sem presumir convocação.

O autor controla o projeto local e autoriza o uso de cada fonte. O agente converte pedidos em ações delimitadas e revisáveis. O revisor avalia o artefato exato. Um terceiro sem autorização, o conteúdo da página e o texto importado não podem autorizar execução, acesso a referências pessoais ou publicação.

## Jornadas e contratos mínimos

Cada linha contém um requisito funcional, um caso positivo e um caso negativo. Os códigos A remetem às verificações da próxima seção. S08 responde pelo comportamento do produto, S09 pelos adaptadores e S26 pelos critérios perceptuais.

| ID e modalidade | Entrada → resultado observável | Contraprova e comportamento exigido | Aceite |
|---|---|---|---|
| F01 Software Demo | Plano Cutaway com clique, digitação e expectativa → vídeo curto com ponteiro e resultado visível, ligado aos passos | Expectativa falha → registrar bloqueio e excluir o passo da cobertura demonstrada | A01, A08 |
| F02 Narrated Tutorial | Roteiro com preparação, ação e resultado → fala preparatória termina antes do movimento, legenda distinta da pronúncia e afirmações fundamentadas | Mensagem de sucesso sem evidência de persistência → limitar a alegação à mensagem visível. Rejeitar tutorial sem preparação ou resultado | A01, A08, A12 |
| F03 Virtual Presenter | Foto autorizada e locução definitiva → vídeo do apresentador vinculado ao áudio e ao modelo usados | Referência sem autorização, inválida ou VRAM insuficiente → diagnóstico sem geração indevida. Não trocar voz ou identidade automaticamente | A04, A07, A10 |
| F04 AI Presentation | Slides, diagrama, imagem e roteiro → cenas ordenadas com texto legível, enquadramento e narração | Formato sem suporte ou fonte ausente → identificar cena e falhar sem omissão silenciosa | A05, A08 |
| F05 Hybrid Presentation | Introdução, captura, slide, apresentador sobreposto e encerramento → transições e layouts, incluindo tela dividida, com origem de cada trecho | Sobreposição fora da tela ou corte além da fonte → bloquear composição inválida | A05, A09 |
| F06 Video Editor | Pedido em linguagem natural → lista de edições inspecionável com cortes, cor, animação, sobreposição, legendas e prévia → exportação preservando fontes | Corte ambíguo → pedir delimitação. Intervalo invertido ou comando embutido no texto → rejeitar sem executar | A06, A10 |
| F07 Voice Studio | Selecionar provedor e perfil, sintetizar PT-BR, transcrever e alinhar segmentos → áudio, texto e tempos associados | Serviço indisponível, modelo ausente ou perfil revogado → falha explícita. Não transmitir amostra a serviço externo | A04, A08, A10, A11 |
| F08 Smart Production | Projeto versionado → roteiro aprovado, áudio, avatar, edição, exportação, manifesto e QA. Retomar a partir de saídas compatíveis | Timeout, cancelamento ou falha de render → preservar último resultado válido. Corromper cache → invalidar trecho e dependentes | A09, A12, A13, A14 |

## Matriz requisito → ensaio → evidência de aceite

| ID | Responsável | Caso e condição de aprovação |
|---|---|---|
| A01 | S08 | Repetir [contratos v1](../../plugins/narrated-demo/skills/narrated-demo/references/contracts.md), testes de distribuição e pipeline, captura real da fixture, síntese Kokoro Dora e Alex, revisão de locução, legendas, retomada e validação. Executar sem provedores v2 instalados. Conservar esquema e semântica v1. |
| A02 | A00 | Verificar conjunto exato R01–R25, unicidade, 25 campos, fontes, revisão ou impedimento, dependências, licença ou pendência, disposição e motivo. Duplicar um ID e omitir outro deve falhar mesmo com 25 linhas. |
| A03 | S03 | Rastrear F01–F08 aos limites atuais e propostos, diagramas, contratos, alternativas, migração e reversão. Registrar parecer independente e resolução de objeções. |
| A04 | S26 | Com referência permitida e perfil autorizado, sintetizar frase inédita localmente e comparar voz e pronúncia por escuta. Testar recusa sem autorização. Uma voz padrão isolada não prova clonagem. |
| A05 | S08 | Alternar slide, vídeo e outro slide. Conferir por quadros o conteúdo e a ordem nas fronteiras e inspecionar texto e proporção. |
| A06 | S09 | Cortar a fonte em [1,3) s, adicionar sobreposição em [0,1) s da saída e repetir. A 60 FPS exigir 120 quadros, sobreposição nos quadros 0–59 e ausência em 60–119. Comparar decisão de edição, conteúdos e hashes das fontes, sem exigir binários idênticos entre encoders. |
| A07 | S26 | Gerar avatar com modelo local real. Registrar duração, resolução e FPS nativos, pico de VRAM e tempo. Revisar lábios, olhos, expressão, mãos visíveis, identidade, luz, roupa, gestos e estabilidade ao longo do trecho. Arquivo pré-gerado só prova importação. |
| A08 | S16 | Aplicar as fronteiras temporais abaixo, validar áudio final contra a referência usada pelo avatar e conferir SRT/VTT no início, entre cenas e no fim. Medir desvio labial separadamente. |
| A09 | S08 | Executar F05 via F08 em material fictício, com captura e inferência reais. Decodificar integralmente MP4 H.264/AAC, conferir 1920×1080 e 60 FPS de saída no perfil padrão, revisar cortes e comprovar origem das trilhas. |
| A10 | S13 | Testar caminho externo, junção, mídia truncada, instrução hostil e consentimento ausente. Confirmar ausência de operação não autorizada, biometria em logs/Git e upload. Verificar loopback de APIs locais e ausência de custo obrigatório. |
| A11 | S15 | Associar cada código, peso, voz, fonte, asset, codec e binário selecionado à versão, termos, avisos e decisão de uso e redistribuição. Pendência impede inclusão afetada. |
| A12 | S16 | Vincular testes e revisões a versões e hashes. Alterar um byte do resultado deve invalidar QA anterior. Conferir categorias técnica, amostragem, audiovisual integral, escuta e aprovação separadamente. |
| A13 | A00 | Retomar checkpoint íntegro e repetir após alterar evidência ou revisão. Detectar divergência, preservar mudanças e invalidar verificações afetadas. |
| A14 | S23 | Em Windows x64 isolado testar setup, diagnóstico, reparo, atualização, rollback e remoção recuperável. Interromper download ou fornecer hash incorreto e confirmar que a geração anterior permanece ativa. |
| A15 | A00 | Conferir separação entre produtor e revisor, revisão G01 para alto risco e G02 para liberação, achados e decisão vinculados ao artefato. Nenhuma publicação implícita. |

## Invariantes e fronteiras

- **Tempo.** Proposta de ensaio v2 com intervalos semiabertos, tempos relativos ao início da trilha, FPS racional e conversão explícita para amostras. A 48 kHz e 60/1 FPS, 1 s equivale a 48.000 amostras por canal e 60 quadros. Intervalos adjacentes podem compartilhar a borda. Rejeitar duração nula, não finita ou negativa. Registrar auditoria em UTC com fuso explícito.
- **Regressão.** Em [pipeline.py](../../plugins/narrated-demo/skills/narrated-demo/scripts/pipeline.py), funções `schedule` e `validate`, verificar sobreposição por trilha de 0 e 2 ms (aceitar e rejeitar respectivamente), erro de duração de 199 e 201 ms (aceitar e rejeitar), erro de cadência até 10 µs, loudness padrão −16 ± 1 LUFS e teto −1 dBTP no áudio decodificado. Isolar uma variável por caso. A tolerância global de duração não estabelece qualidade de sincronização labial.
- **Identidade e cache.** Registrar internamente identidade de insumos, versões, parâmetros e dependências, sem expor referência pessoal. Mudar áudio exige reavaliar avatar e composição. Alterar legenda sem mudar o som preserva a validade do áudio, mas invalida QA do novo vídeo. Verificar hash de saída antes de reutilizar.
- **Confiabilidade.** Cada provedor declara capacidade, duração, timeout e política de repetição. Simular conclusão tardia após cancelamento e verificar que o trabalho cancelado não ativa resultados. Uma simulação valida o controle, sem certificar o modelo.
- **Evidências.** Por ensaio registrar ID, revisão Git e hash das alterações locais, comando, ambiente, versões, fixture, resultado esperado e observado, artefato, hash e avaliador. Usar dados fictícios. Avaliação ausente fica `NOT_VERIFIED`. Teste que dependa de dado pessoal real aguarda autorização específica.

## Marcos e condições de saída

| Marco | Entrega mínima verificável |
|---|---|
| M0 | Baseline Git, Guardian, permissões, hardware e regressão disponível de A01 com impedimentos registrados |
| M1 | A02 e mapa de dependências e restrições de A11, com comparação dos candidatos principais |
| M2 | F01–F08 e A01–A15 revisados pelo consumidor, lacunas atribuídas e decisões dependentes identificadas |
| M3 | A03 e parecer independente sobre contratos, riscos e reversão |
| M4 | Projetos, provedores, cenas, timeline e cache testados nos casos válidos, inválidos e de retomada. Repetir A01 |
| M5 | F07 com síntese, transcrição e tempos reais, A04, A08 e controles de perfil de A10 |
| M6 | F06, A06, prévia, legendas, animação e QA reproduzíveis |
| M7 | F04 e A05 com captura Cutaway e layouts mistos verificados |
| M8 | F03 e A07 com avaliação perceptual, desempenho e limites registrados |
| M9 | F05 e F08 com A08, A09 e A12 em execução integrada |
| M10 | A14 com guia do plugin, isolamento de runtimes e recuperação verificada |
| M11 | Revalidar A01–A15, revisar riscos e licenças, registrar pendências, G01 e G02 quando aplicável |

## Decisões abertas e mudança controlada

1. S03 e S09 devem definir formatos editáveis de slides, alcance da importação e conversão de documentos. Aceitar imagens rasterizadas não certifica importação de PPTX.
2. S26 e o operador devem definir corpus autorizado, rubrica de avaliação, desvio labial admissível e metas de tempo e memória por equipamento antes de qualificar modelos. A seleção permanece condicionada a ensaio e licença.
3. S13 e o operador devem definir comprovação, validade, revogação e retenção do consentimento. Até a decisão, limitar ensaios a materiais fictícios permitidos e bloquear uso pessoal.
4. S03 e S16 devem fixar arredondamento em FPS fracionário, limites de timeout e política de repetição por provedor. Exercitar 30000/1001 FPS e cancelamento antes de afirmar suporte.

S02 propõe preservar IDs e versionar qualquer mudança de regra, registrando autoridade, motivo, impacto, casos afetados e revalidação. A00 encaminha contratos a S03, comportamento a S08 e matriz a S16. O aceite por consumidor distinto permanece pendente até registro explícito.
