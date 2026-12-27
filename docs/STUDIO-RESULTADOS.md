# Narrated Demo Studio 3.0.0 · evidências por rodada

Este histórico reúne ensaios de desenvolvimento, com versões de movimento, ambientes e critérios próprios. O [núcleo do Studio](STUDIO.md) usa Kokoro. Os ensaios com fotografia, clonagem e animação neural tratam de recursos experimentais instalados separadamente. Consulte as [validações por versão](VALIDATION.md) para distinguir as verificações do produto dos ensaios de laboratório.

A rodada local 3.1.0-dev.1 possui [evidências da Fase A](MOVIMENTO-V8.md), separadas dos resultados históricos desta página.

## Integração de voz e foto · 27/12/2026

Rodada local em Windows com o runtime importado, entradas fictícias, prévias 960×540 a 60 fps e H.264 NVENC. A captura do plugin e os ensaios de 180 e 300 s têm protocolos diferentes. Estes clipes curtos verificam integração. A contagem de detecções não mede semelhança, naturalidade ou sincronização percebida.

| Caso | Duração em quadros | Evidência |
|---|---:|---|
| QwenClone, LivePortrait, LAM | 1413 | 9 cenas em dois lotes, com retrato na primeira e na última. 171 de 171 poses detectadas. RTX 4050 Laptop. Pico de alocação PyTorch de 2303 MiB na voz e 1616 MiB na animação, em etapas separadas |
| Alex em relevo | 749 | Kokoro pm_alex e OpenGL Intel UHD Graphics 770. 373 de 375 poses detectadas |
| Dora com LivePortrait e LAM | 735 | Kokoro pf_dora e visemas originais. 366 de 368 poses detectadas |
| QwenLab | 198 | Vetor sintético fixo com vídeo e sobreposição. Recibo conferido |

O [preparo](REFERENCIAS.md) usou a voz artificial eSpeak de 22.050 Hz, sem amostras saturadas, e dois retratos fictícios. O fluxo recusou a declaração inativa antes da execução. Os quatro vídeos passaram pela verificação do recibo. A rodada de nove cenas comprovou a troca de lote. O limite de 24 foi exercitado com processo de voz simulado. A [comparação Claire](A2F.md) sobre a prévia anterior da Dora usou 368 poses e 169 dimensões. A correlação de resposta de 0,340 é específica desse estímulo.

Os arquivos privados ficam fora do repositório. Nesta máquina, os resultados estão em `../lab49/test-combo`, `test-relevo`, `test-kokoro` e `test-lab` no mesmo diretório de ensaio. Para repetir, use um novo destino, mantenha o enquadramento fixo e confira os hashes e a decisão de uso antes de renderizar.

## Movimento v7 · resultados registrados

Na RTX 4050 Laptop, o [ensaio v7](MOVIMENTO-V7.md) usou as vozes Kokoro originais com LivePortrait, LAM, lote 2 e NVENC. O registro local `../show12/tests.log` citado no relatório corresponde a 110 testes aprovados naquela rodada. Consulte também o [mapa Archify de qualidade](atlas/qualidade.html).

| Perfil | Duração | Quadros a 60 fps | Poses detectadas | Transições medidas | Variação de mouthPucker em round frente à v5 |
|---|---:|---:|---:|---:|---:|
| Alex · pm_alex | 180 s | 10.800 | 5.400/5.400 | 14/14 | +17,3% |
| Dora · pf_dora | 300 s | 18.000 | 9.000/9.000 | 19/19 | +21,7% |

A comparação longa inclui as mudanças da [v6](MOVIMENTO-V6.md) sobre a [v5](MOVIMENTO-V5.md). Nos clipes curtos contra a v6, faltaram duas detecções por vídeo. As métricas descrevem dois retratos sintéticos e não resolvem a preferência perceptual. Para repetir as medições, consulte o [protocolo iniciado na v4](ENSAIOS-LONGOS.md).

## Histórico de 26 de dezembro de 2026

Os [ensaios neurais](NEURAL.md) registram a terceira e a quarta iterações, incluindo o alinhamento por fonemas. A [quinta iteração](REALISMO.md) reúne movimento v3, produção prolongada e o [ensaio NVIDIA](A2F.md). Os caminhos relativos fora do checkout são referências ao laboratório privado. Os números abaixo pertencem às respectivas rodadas.

## Segunda iteração · clonagem e apresentadora

A00 reconferiu 28 evidências sem divergências. O roteador do Guardian 2.4.4 indicou alto risco. S08 implementou a síntese em lote, S14 a declaração e a validação das referências. A00 integrou a CLI, o renderizador, o diagnóstico, os testes de mídia e as correções. S13 revisou os limites de confiança e G01 revisou código e artefatos independentemente. A sessão permaneceu local, sem avaliação de prontidão para publicação. O teste usou um retrato fictício gerado para a tarefa e duas amostras do sintetizador eSpeak. A permissão local não autoriza material de pessoas reais.

| Evidência | Ensaio 1 | Ensaio 2 |
|---|---:|---:|
| Saída local em show4 | studio | presenter |
| Referência de voz | pt-br | pt-br+f3 |
| Duração final | 16,667 s | 14,2 s |
| Quadros de retrato 640×640 a 30 fps | 500 | 426 |
| Quadros decodificados 1920×1080 a 60 fps | 1.000 | 852 |
| Volume e pico | −16,24 LUFS e −1,43 dBTP | −16,05 LUFS e −1,49 dBTP |
| Carga do modelo CUDA | 3,06 s | 2,81 s |
| Preparação da referência | 18,75 s | 19,81 s |
| Síntese das três falas | 35,66 s | 58,01 s |
| Pico alocado e reservado pelo PyTorch | 2.309 e 2.438 MiB | 2.379 e 2.616 MiB |
| Render do retrato | 5,09 s | 6,42 s |
| Tempo total medido pela CLI | 100,05 s | 124,14 s |

As entradas diferem em voz, texto e montagem. A segunda execução coincidiu com testes da base. Os tempos não são um benchmark comparativo. A RTX 4050 Laptop processou Qwen e NVENC. A Intel UHD Graphics 770 processou a malha. Os 60 fps se referem ao arquivo composto. O retrato usa a mesma pose por dois quadros. O áudio mono de 48 kHz é contínuo nas duas entregas.

- SHA-256 do primeiro MP4 em show4/studio/final.mp4 é 24b5bae4f6c1ece949515015329b66fa6693ab8481bd25b3b806653222b9996d.
- SHA-256 do segundo MP4 em show4/presenter/final.mp4 é 9903e93597032a061c99320b3ba26d31b7f21c6c6e2fa5bbfd9728502a0f6e30.
- G01 conferiu os seis hashes de cada entrega. Os relatórios qa.json, timeline.json e receipt.json estão nos diretórios privados correspondentes. O teste de integridade não autentica o autor.
- A00 ouviu as duas faixas e inspecionou amostras das três cenas. A fala mantém timbre artificial. A pausa antes da conclusão passou de 5,39 s para 0,68 s. A captura de origem inclui o aviso de preenchimento obrigatório antes de registrar o pedido. Não houve validação de identidade ou naturalidade por público humano.
- A análise local show4/measure.py mediu na região da boca a proporção de pixels com luminância inferior a 57 em janelas de 1/30 s. Excluiu oito poses de cada ponta e comparou RMS acima de 800 com abaixo de 50 em PCM16. No segundo vídeo a região escura ocupou 23,7–26,9% durante a fala e 2,6–3,3% nas pausas. O indicador é específico desta foto, luz, recorte e resolução. Evidência de movimento com o áudio, sem comprovar correspondência fonética.
- A primeira tentativa foi rejeitada por descontinuidade de 33,3 ms no AAC. A reprodução com seno de 440 Hz e 800.000 amostras mostrou o salto no quadro de áudio 646. A correção após loudnorm reamostra a 48 kHz e reconstrói PTS pela contagem de amostras. O controle de qualidade original foi preservado.
- S13 pediu controle de caminhos e renovação da checagem imediatamente antes de gerar voz. Foram adicionados controles de volume local, reparse, separação do runtime, vínculo das mídias e comparação dos insumos preparados. O diagnóstico gráfico confere os módulos antes da importação. G01 identificou que o primeiro teste de permissão ausente falhava por caminhos inconsistentes. O teste corrigido valida os caminhos antes de exigir a negativa e uma simulação adicional cobre revogação após o QA.
- A suíte final do Studio passou em 47 casos com runtime explícito, incluindo o teste de hard link que exigiu execução fora do sandbox. A base passou em 39 testes e no autoteste de captura e retomada com Alex e Dora. Logs show4/tests.log e studio4-base-*.log. G01 revisou as evidências sem reproduzir as execuções.

**Situação dos marcos na segunda iteração.** M1 e M3 receberam novas decisões e licenças dos componentes gráficos. M4–M9 têm demonstração funcional com autorização, síntese por referência, slides, vídeo, inserção da apresentadora e controle de áudio. M10 ganhou verificação de módulos. M11 tem parecer apenas para o recorte sintético. Naquela etapa ficaram pendentes reconhecimento de fala, avaliação de identidade e sincronismo fonético, alternativas neurais licenciadas, contenção de rede no sistema operacional, instalador modular, recuperação em máquina limpa e auditoria integral de distribuição. Consulte o [guia da apresentadora](PRESENTER.md).

## Histórico da primeira iteração

### Escopo e governança

A00 usou o Guardian 2.4.4 instalado e revisou a proposta do roteador para arquitetura de alto risco. O checkout inicial feature/studio-v3 partiu da tag v2.0.0 em f1ecb02f52bc870ce1ee4dac21c46ad728a19c64. A comparação do Guardian com a revisão pública fcf0864e2b845192d98389500db376e67b60cf5e abrange VERSION e tools/guardian.py. Ambiente Codex com escrita limitada ao workspace e acessos externos controlados. As orientações de [agentes](https://developers.openai.com/codex/multi-agent), [instruções](https://developers.openai.com/codex/guides/agents-md), [skills](https://developers.openai.com/codex/skills) e [configuração](https://developers.openai.com/codex/config-reference) embasaram a separação de tarefas. Os planos de arquitetura, requisitos, desenvolvimento e verificação foram consultivos.

S02 levantou requisitos. S03, S09 e S26 pesquisaram avatar, composição e voz. S05 produziu o layout, S09 implementou vídeo e A00 integrou contrato, síntese, recibos, controles e testes. G01 examinou as decisões antes da implementação e reviu o resultado e o cache sem produzir código. Segurança especializada, governança dos dados e licenças transitivas ficam pendentes antes de dados reais ou distribuição. Não houve G02, instalação pública ou alteração do Guardian.

## Verificações locais

| Verificação | Resultado observado |
|---|---|
| Base e árvore candidata | Em cada uma, 11 testes de distribuição, 8 de entrega, 13 do pipeline, 6 de captura e 1 de mídia passaram. Autoteste de captura e retomada com Dora e Alex passou nas duas árvores |
| Diagnóstico | Python 3.12.10, Node 24.11.0, FFmpeg e ffprobe 9.0.2, ONNX Runtime 1.30.0 e Microsoft VCLibs Desktop. Hashes dos binários e modelos da base conferidos |
| Novos testes | 15 passaram com runtime explícito. Incluem corte T01 repetido, vídeo curto, PNG, normalização de FPS, orçamento de pixels, slides, campos, cache, inventário, caminhos, interrupção simulada e timeout real |
| Exportação | Dora, três cenas com captura de teste da base entre dois slides, H.264 NVENC em RTX 4050 Laptop, 1920×1080, 60/1, AAC mono 48 kHz. 936 quadros decodificados, 15,6 s, −16,90 LUFS, −1,48 dBTP |
| Prévia | libx264, 960×540. Mesmos 936 quadros em duração, cadência e cortes. Arquivos de projeto, timeline, SRT e VTT idênticos em bytes com reaproveitamento de fala |
| Integridade | Cópias com legenda ou WAV adulterado recusadas. Três entradas de cache conferidas, 12 modificações de chave invalidadas ao variar texto, perfil, modelo e vetores. O recibo é local e não autentica o emissor |
| Inspeção amostral | Oito imagens a cada dois segundos mostram abertura, preenchimento, confirmação e encerramento. A primeira fonte continha legenda antiga. A versão entregue usa a composição anterior às legendas |

O teste de regressão foi executado antes do último ajuste no cache e nas dimensões da CLI isolada. O código da skill permaneceu intacto. A suíte nova e o par exportação/prévia foram reexecutados após os ajustes. Não somar as repetições da base como novos casos. As durações do ensaio final foram 15,84 s de preparação e voz, 12,56 s de render e 9,41 s de QA. Na prévia com cache foram 3,33 s, 6,36 s e 2,92 s. Houve carga concorrente, com resoluções e encoders distintos. Uma execução não mede ganho causal ou desempenho sustentado.

## Procedência

Os logs locais ficam no diretório acima do checkout com prefixos base3-test_, baseline3-voices, studio3-test_, studio3-voices e studio3-new. Os diretórios studio-showcase/export e studio-showcase/review guardam resultado, timeline e recibo por geração. Esses binários não entram no repositório. Os hashes SHA-256 são específicos do ensaio.

| Evidência | SHA-256 |
|---|---|
| MP4 de exportação | 0f345dedd0edecd8db2a8b1f5cef872807afb101a6d916c610d0e27402000089 |
| MP4 de prévia | 74ef14d9bdfa775429a690702c49e22cb2cbaa02785a99cb3f8950344c9daf95 |
| Timeline comum | 707daf10b922ddf446ea0f3a4714967a9183f3388e8d091ebd2e5c857bab4db9 |
| studio3-new.log | 7feaf9a576bdadec1367bf8c356da6ff75a10ab09d073b5f2ab09a27c0e3b625 |
| studio3-voices.log | 44b550c14fe9d2f35614e06f64cfda39bc445a6ec899ec635841c0b19b4080c1 |

## Parecer e limites de aceite

G01 apontou que alongar um corte fixo violaria T01. O núcleo agora rejeita excesso. O executor da CLI delimita tempo inclusive na validação. Depois da implementação, G01 pediu runtime explícito nos testes e limite de pixels. Ambos foram corrigidos e revistos. G01 conferiu 12 hashes de entrega e seis de cache do último par. Parecer favorável apenas para mídia sintética local de origem confiável. Revisão estática e de artefatos, sem reexecução pelo auditor. Não houve escuta perceptual completa ou aprovação humana.

| Marco | Situação |
|---|---|
| M0 | Diagnóstico e comparação local realizados |
| M1 | 25 repositórios acessados. Inventário estrutural conferido. Auditoria amostral, sem atestado de toda a cadeia de licenças ou execução de cada upstream |
| M2–M3 | Oito jornadas, 15 critérios, arquitetura e revisão inicial. Questões de produto e limites de inferência abertos |
| M4 | CLI, projeto, cenas, relógio e cache de fala funcionais. Compatibilidade por separação. Migração universal e cache de render pendentes |
| M5 | Kokoro ativo e vetor Qwen de laboratório. Sem clonagem pessoal integrada, ASR ou homologação de voz brasileira personalizada |
| M6–M7 | Edição declarativa, cortes, fades, legendas externas, prévia, slides, imagens e vídeo. Sobreposição de vídeo testada. Faltam animações avançadas e importadores de apresentações |
| M8–M9 | Avatar condicionado às licenças e desempenho. Nenhum vídeo com pessoa, prova de identidade ou lipsync. Integração híbrida com apresentador em aberto |
| M10–M11 | Integração no instalador, operação em ambiente limpo, auditoria final e aceite completos pendentes |

A qualificação de voz requer amostras maiores e avaliação perceptual. Os ensaios iniciais constam abaixo. Um ensaio de avatar depende da resolução das licenças de detectores, mapeamentos e pesos. Qualquer nova integração exige rever riscos e repetir testes. Consulte o [guia](STUDIO.md).

## Complemento de M6

Com a sobreposição opcional, 17 testes passaram no total na suíte Studio. Os dois casos adicionais cobrem o contrato, os quatro cantos, tamanho, ausência de áudio secundário e rejeição de fonte curta. O arquivo studio3-overlay.log tem SHA-256 832472724d956b1de58ea98e482f94591db828f7a0b5b24c76d7ad74c6ad5d71. A versão com ampliação do formulário em studio-showcase/zoom usou os mesmos WAVs verificados, 486 quadros de vídeo sobreposto a partir do quadro 264 e 936 quadros totais. O MP4 NVENC tem SHA-256 d9f076d91a87f9e25a6424458e6294f8c49141e8c77b2f66b9fd628dc1d1269f e medição de −16,90 LUFS e −1,48 dBTP. A sobreposição mostra uma área da mesma fonte. O experimento não avalia um apresentador gerado.

## Complemento de M5 e regressão final

A referência eSpeak de 5,723 s e a fala gerada usam frases distintas. A referência não representa uma pessoa. O teste em [ambiente separado](../experiments/voice/README.md) carregou o Qwen3-TTS Base 0.6B e o tokenizador locais. A primeira tentativa saiu com 0xC0000005 depois de detectar a GPU. A execução posterior carregou Microsoft VCLibs Desktop verificado, com diagnóstico de falhas, e teve sucesso. O ensaio não isolou uma causa única do erro nativo.

Na RTX 4050 Laptop, PyTorch 2.8.0 cu128, BF16 e SDPA, o modelo carregou em 3,38 s. A inferência levou 30,60 s e produziu 2,88 s de áudio mono a 24 kHz. Razão de 10,62 s por segundo gerado. Picos do alocador de 2.291 MiB em uso e 2.446 MiB reservados. Tempo de importação e verificação não incluído. O resultado é inteligível na escuta amostral, com timbre robótico. Não há autenticação de identidade, avaliação perceptual independente nem comprovação de desempenho em tempo real.

A integração recebe apenas o vetor de teste fixado por SHA-256 5ccf05f6c3daa186fe79e0f14f887d351d6edd6d5ab0992f62830767604df9b1 e a frase “O pedido foi salvo. Confira a mensagem na tela.”. O teste inicial de mixagem falhou por volume. Na reprodução diagnóstica, a normalização isolada atingiu −17,34 LUFS. O perfil de ensaio aplica compressão 3:1 antes da normalização. A entrega em studio-showcase/qwen passou com 198 quadros, 3,3 s, −16,52 LUFS e −1,45 dBTP. O MP4 tem SHA-256 ccced211a7b33d9d488eff0706d7fa404df665ed306c7976b4e1af901bf325c1.

S13 revisou validação de hashes, leitura da mesma amostra em memória e controles contra descoberta por shell. O teste negativo recusou referência adulterada inclusive com Python otimizado. G01 confrontou o WAV, as métricas, a lista permitida, o QA e os seis hashes da entrega. Parecer restrito ao experimento. A integração não aceita outra voz nem sintetiza texto livre via Studio. Nenhum modelo foi adicionado à distribuição.

Após a última integração foram repetidos os 39 testes da base e a captura com retomada de Alex e Dora. Os 19 testes do Studio passaram com runtime explícito. Os 58 casos excluem o autoteste adicional e as renderizações manuais. Logs locais studio3-final-*.log, métricas em voice-lab3/metrics.json, saída da inferência em voice-lab3/native.log. O log studio3-final-new.log tem SHA-256 8fb75bb3e0b5a913bbd838d978ce1e32a3b3d15d888ff58c54908ea54ffc59db.

Uma segunda execução em diretório temporário novo, pelo lançador documentado, gerou bytes idênticos. O carregamento levou 3,33 s e a inferência 29,56 s com o mesmo pico de reserva. Métricas em voice-lab3/reproduction/metrics.json. Os dois testes usaram semente 3 e a mesma máquina. Não há garantia de determinismo entre hardwares ou versões.
