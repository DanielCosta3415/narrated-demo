# Quem interpreta o pedido, produz o vídeo e verifica a entrega?

**M1 · 26/12/2026 · R01, R02 e R25 · PARTIALLY_VERIFIED**

> **Leitura atual.** A investigação abaixo registra a base do plugin 2.0.0. O [Narrated Demo Studio — AI Video Production, Voice & Virtual Presenters](../STUDIO.md) tem [entrada própria](../../studio/__main__.py) e grava `receipt.json` na pasta de saída. No [fluxo de referências](../REFERENCIAS.md), `draft` cria um rascunho inativo com validade expirada. O comando `preflight` [confere o projeto e a autorização exigida](../../studio/intake.py) antes da produção. A verificação do vídeo produzido é uma etapa separada.

O Codex ajuda o autor a definir o roteiro e as decisões de edição. O Narrated Demo valida dados e produz mídia localmente. O Guardian coordena o trabalho de engenharia. A separação mantém o plugin utilizável sem instalar a equipe de revisão ou um servidor de linguagem.

Os recortes de código foram conferidos nas revisões de `main` abaixo. As releases são as referências registradas na coleta, sem inferir que cada tag coincide com o HEAD examinado. Consulte o [inventário comparativo](REPOSITORY-INVENTORY.md) para as demais alternativas.

## R01 · Narrated Demo · CORE_INTEGRATION

[DanielCosta3415/narrated-demo, f1ecb02](https://github.com/DanielCosta3415/narrated-demo/tree/f1ecb02f52bc870ce1ee4dac21c46ad728a19c64) · v2.0.0 · [MIT](https://github.com/DanielCosta3415/narrated-demo/blob/f1ecb02f52bc870ce1ee4dac21c46ad728a19c64/LICENSE) para o código próprio. Os [termos dos componentes externos](../../THIRD_PARTY.md) continuam separados, inclusive para vetores de voz, pesos, FFmpeg e fontes.

| Fronteira | Comportamento observado | Invariante para a 3.0.0 |
|---|---|---|
| Descoberta no Codex | O [marketplace](../../.agents/plugins/marketplace.json) aponta para o plugin local. O [manifesto](../../plugins/narrated-demo/plugin.json) indica a skill de setup. A [configuração da skill](../../plugins/narrated-demo/skills/narrated-demo/agents/openai.yaml) desabilita ativação implícita. | Manter invocação explícita. Um manifesto válido não comprova descoberta na interface gráfica ou instalação do novo código. |
| Execução | [runtime.py](../../plugins/narrated-demo/app/runtime.py) resolve o runtime, executa o diagnóstico e despacha captura, síntese ou revisão conforme o comando. [capture.mjs](../../plugins/narrated-demo/skills/narrated-demo/scripts/capture.mjs) fornece dependências Node e idioma ao gravador Cutaway. | Conservar o diagnóstico e a captura desktop independentes dos provedores de avatar. Não substituir o pipeline pelo renderizador JavaScript incluído em Cutaway. |
| Conversão | No [pipeline original](https://github.com/DanielCosta3415/narrated-demo/blob/f1ecb02f52bc870ce1ee4dac21c46ad728a19c64/plugins/narrated-demo/skills/narrated-demo/scripts/pipeline.py#L353), build lê a captura, valida unidades, agenda vozes e chama render. schedule depende de índices e tempos da captura. | Dar identidade própria a cada cena de slide ou vídeo. Não inventar cliques nem atribuir a uma tela de exemplo uma ação persistida em serviço real. |
| Entrega | [delivery.py](../../plugins/narrated-demo/skills/narrated-demo/scripts/delivery.py) confere hashes, QA e configuração da geração apontada por active.json. Cache de trabalho e mídia aprovada têm funções diferentes. | Manter a leitura de manifesto v2 e a geração anterior em caso de falha. Identificar mudança de contrato antes de reutilizar uma saída. |

O [manifesto Node](../../plugins/narrated-demo/dependencies/package.json) fixa Playwright 1.63.0. Na [lista Python](../../plugins/narrated-demo/skills/narrated-demo/assets/requirements.txt), Kokoro ONNX 0.6.1 e ONNX Runtime 1.30.0 coexistem com NumPy 2.5.3, Pillow 12.3.0, SoundFile 0.14.0, phonemizer 3.4.0 e espeakng-loader 0.2.4. Compatibilidade desses pins com novos modelos não foi demonstrada. Manter ambientes de inferência opcionais separados reduz o risco de quebrar a voz existente.

### Evidência de regressão anterior à evolução

Leitura dos registros locais de M0 produzidos por A00 na base f1ecb02. Estes números descrevem a execução do baseline, sem reclassificar os testes do candidato.

| Log local | Resultado |
|---|---|
| `base3-test_distribution.log` | 11 testes, OK |
| `base3-test_delivery.log` | 8 testes, OK |
| `base3-test_pipeline.log` | 13 testes, OK |
| `base3-test_capture.log` | 6 testes, OK |
| `base3-test_media.log` | 1 teste, OK |
| `baseline3-voices.log` | Três ações, duas execuções com retomada concluídas |

Nos dois arquivos locais `baseline3-voices/<voz>/integration-tests.json`, os registros indicam preservação de hashes e horários dos estágios, rejeição de modelo ausente, rejeição de tempo inválido e QA vinculado ao arquivo final. Os SHA-256 declarados foram `b4fd2d3b7bf68e255a4f70702296106e22d6da68206ed024a68a58abc7a532d5` para Dora e `99351d382aa632195bb22c093a6e6ca6b1543d9ccdb75f295974f58dc65ce743` para Alex. Esta inspeção não recalculou os hashes dos MP4 nem avaliou sua naturalidade. Os logs e arquivos de mídia não fazem parte da distribuição.

## R02 · Full-Stack Guardian · CORE_INTEGRATION na engenharia

[DanielCosta3415/fullstack-guardian, fcf0864](https://github.com/DanielCosta3415/fullstack-guardian/tree/fcf0864e2b845192d98389500db376e67b60cf5e) · referência v2.4.4 · [MIT](https://github.com/DanielCosta3415/fullstack-guardian/blob/fcf0864e2b845192d98389500db376e67b60cf5e/LICENSE). O arquivo VERSION da instalação por usuário também informa 2.4.4. Não se deduz igualdade byte a byte com a revisão pública.

O [roteador Python](https://github.com/DanielCosta3415/fullstack-guardian/blob/fcf0864e2b845192d98389500db376e67b60cf5e/tools/guardian.py#L136) usa regras e o módulo guardian_intent. A inspeção evita percorrer links, diretórios de dependências e o estado local de continuidade. Os [testes do repositório](https://github.com/DanielCosta3415/fullstack-guardian/blob/fcf0864e2b845192d98389500db376e67b60cf5e/tests/test_guardian.py) distinguem validação do catálogo, casos de roteamento e avaliação de risco. Foram lidos, sem execução externa.

O roteamento propõe especialistas. A00 verifica disponibilidade, delimita tarefas e confronta resultados. Preservar a instalação existente e separar checkpoints de engenharia dos manifestos audiovisuais. O plugin não deve carregar o Guardian, seus perfis ou seu estado em tempo de execução. Um checkpoint consistente não substitui testes sobre a revisão atual.

## R25 · Ollama · REJECTED_WITH_REASON para o núcleo

[ollama/ollama, 09eb4b8](https://github.com/ollama/ollama/tree/09eb4b80afb0ea8b8cb321362421c0c16d0451f9) · referência v0.40.26 · [MIT](https://github.com/ollama/ollama/blob/09eb4b80afb0ea8b8cb321362421c0c16d0451f9/LICENSE) para o código. Nenhum modelo selecionado. Termos dos pesos dependem do artefato.

O [executável](https://github.com/ollama/ollama/blob/09eb4b80afb0ea8b8cb321362421c0c16d0451f9/main.go) inicializa uma CLI com Cobra. O [go.mod](https://github.com/ollama/ollama/blob/09eb4b80afb0ea8b8cb321362421c0c16d0451f9/go.mod) declara Go 1.26.12, Gin e go-sqlite3, entre outras dependências de compilação. O [README](https://github.com/ollama/ollama/blob/09eb4b80afb0ea8b8cb321362421c0c16d0451f9/README.md) descreve Windows e requisição local a /api/chat. O [servidor de inferência](https://github.com/ollama/ollama/blob/09eb4b80afb0ea8b8cb321362421c0c16d0451f9/llm/server.go#L61) expõe carga com seleção de dispositivos, estado, chat, geração e embeddings.

O uso proposto se sobrepõe à elaboração de roteiro e interpretação de instruções pelo Codex. No ambiente de 6.141 MiB de VRAM, carregar outro modelo poderia competir com voz e avatar. Não houve ensaio de memória do Ollama. A decisão evita instalar um servidor sem demanda independente. Reabrir apenas se houver requisito de roteirização sem Codex, modelo licenciado, benchmark local de memória e avaliação de privacidade. Mesmo nessa hipótese, o motor deve validar as decisões de edição antes de executá-las.
