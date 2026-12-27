# Studio 3.0.0 em desenvolvimento

Consulte a [recalibração labial e os ensaios de três e cinco minutos da v7](../MOVIMENTO-V7.md).

Consulte a [prévia v6 de microexpressões e gestos guiados pela fala](../MOVIMENTO-V6.md).

Veja a [calibração do arredondamento dos lábios e das expressões na v5](../MOVIMENTO-V5.md).

Consulte os [ensaios de três e cinco minutos com movimento v4](../ENSAIOS-LONGOS.md).

## Auditoria e contexto

A [arquitetura vigente](../ARQUITETURA.md) liga a skill do Codex a um runtime Windows versionado. O instalador valida uma geração antes da troca de ponteiro. Playwright e a adaptação de Cutaway registram ações e evidências. Em pipeline.py o roteiro vincula unidades às ações, Kokoro gera fala, schedule define pausas, FFmpeg compõe, validate decodifica e delivery publica uma geração. Essa ordem protege a correspondência entre fala e ação. O cache de fala não representa identidades novas. O esquema de captura não cobre slides, trilhas arbitrárias ou edição de vídeo. Não há servidor de produto obrigatório. GitHub Actions testa a distribuição fora da execução cotidiana.

Base f1ecb02, tag v2.0.0, Windows x64, 16.103 MiB RAM, 434 GB disponíveis na leitura, RTX 4050 Laptop 6.141 MiB driver 621.47. Runtime de ensaio pré-existente com marcador 1.0.0, Python 3.12.10, Node 24.11.0, FFmpeg 9.0.2 e ONNX Runtime 1.30.0. O marcador do runtime não identifica a versão do código. WSL ausente. NVENC H.264 codificou 60 quadros 1080p de testsrc2. Recursos externos são avaliados no [inventário](../research/REPOSITORY-INVENTORY.md). Os [requisitos](REQUIREMENTS.md) definem os critérios de aceite.

## C4 e sequência proposta

~~~mermaid
flowchart LR
  Autor --> Codex --> Projeto[JSON local revisável]
  Codex --> Legado[Skill 2.0]
  Legado --> Captura[MP4 validado]
  Captura --> Editor
  Projeto --> Editor[CLI Studio e EDL]
  Editor --> Voz[Kokoro ou provedor isolado]
  Voz --> Relogio[Timeline em quadros]
  Relogio --> Layout[Slides e cortes]
  Relogio --> Avatar[Provedor opcional]
  Layout --> Composicao[FFmpeg]
  Avatar --> Composicao
  Composicao --> QA[Decodificação e recibo]
~~~

~~~mermaid
sequenceDiagram
  participant C as CLI
  participant V as Voz
  participant F as FFmpeg
  participant D as Diretório local
  C->>C: validar esquema, fontes e política
  C->>V: sintetizar texto por cena
  V-->>C: WAV medido
  C->>C: resolver intervalos e legendas
  C->>F: compor por quadro e normalizar áudio
  F-->>D: prévia ou master temporário
  C->>D: validar, gravar recibo e promover diretório novo
~~~

## Decisões

1. ADR 01. CLI experimental separada no checkout, reutilizando o runtime e as funções verificadas da v2. Sem mudanças em manifesto, instalação, capturas ou configurações antigas. Importar o MP4 como vídeo mudo exige nova narração e não reconstrói as evidências de ações. Retorno imediato pela skill 2.0. Integração no pacote depende de M10.
2. ADR 02. O Codex prepara um JSON declarativo com schema_version 3 e scenes ordenadas. Cada cena tem id único, kind, text e frames (duração fixa no vídeo, mínima nos demais tipos). slide usa title e body. image e video usam source relativo. Vídeo usa in_frame após normalização a 60 fps. fade opcional não sobrepõe falas. Uma faixa PCM 48 kHz com 800 amostras por quadro, intervalos semiabertos, legenda pela fala medida. Prévia e entrega compartilham EDL. Rejeitar cortes além da fonte e fala que exceda o corte. Exportar em H.264 AAC com escolha explícita de CPU ou NVENC.
3. ADR 03. Processo de voz recebe texto e perfil e devolve PCM com taxa identificada. Começar com Kokoro. Qwen separado por causa da incompatibilidade de dependências. Avatar recebe áudio final e retrato com autorização vinculada ao hash, devolve vídeo sem áudio utilizável e metadados de proveniência. Validar duração e identidade antes de permitir sobreposição. Perfis biométricos ficam desativados até eficácia de isolamento, consentimento, revogação e licença demonstrados. Evitar concorrência entre inferência e codificação na VRAM limitada.
4. ADR 04. Projeto e mídias são dados. Rejeitar opções desconhecidas, URLs, travessia e arquivos especiais. Executáveis vêm do runtime confiável escolhido pelo operador. Permitir apenas formatos locais explicitamente identificados, sem shell nem filtros do projeto. Trabalhar em pasta privada, sem troca de entrega antiga. Prazo por subprocesso, sem repetição automática. Cancelamento descarta a geração incompleta. Cache futuro exige hash de conteúdo, provedor, modelo, parâmetros e autorização vigente. Risco residual de decodificadores exige arquivos de origem confiável e limites de tamanho e duração.

## Marcos e responsáveis

A00 conduz a análise. Guardian 2.4.4 local coincide em VERSION e guardian.py com R02. S02 especifica jornadas, S03 avalia avatar, S09 edição, S26 voz e G01 revisa independentemente. A seleção cobre os limites reais do protótipo. Sem infraestrutura nova, publicação, acesso a contas ou distribuição de pesos. Segurança, privacidade, distribuição e qualidade de produto permanecem obrigações para a integração ampla.

M0–M3 estabelecem baseline, pesquisa amostral, requisitos e esta decisão. M4 introduz o contrato. M5 ensaia voz separada. M6–M7 exercitam cortes e slides. M8 depende de pesos e viabilidade. M9 exige produção mista real. M10 exige instalação limpa e recuperação. M11 exige auditoria do conjunto. São critérios de saída, não declaração de conclusão.


## Decisões da segunda iteração

**ADR 05.** O provedor QwenClone recebe o WAV autorizado, sua transcrição e os textos por um canal local para um processo CPython separado. Os pesos ficam em instalação confiável fora do plugin. Uma única representação da voz atende ao lote, sem gravar o vetor no cache ou no projeto. A morte do processo libera a VRAM antes da composição. Uma falha invalida o lote inteiro. O programa não troca o perfil implicitamente.

**ADR 06.** Adotamos um renderizador local de relevo 3D para testar o retrato animado sem incorporar modelos de licença pendente. O Studio não baixa pesos para o rosto. OpenGL recebe os centros dos olhos e a linha dos lábios, aplica a textura na malha e anima a mandíbula com dados de áudio. A marcação manual requer foto quadrada frontal. Aceitar uma foto lateral, inferir identidade facial e sincronizar fonemas continuam fora da qualificação. Os candidatos neurais de R07 a R24 permanecem nas disposições do inventário.

**ADR 07.** Uma autorização externa ao projeto vincula hashes dos bytes do projeto, referências e demais arquivos usados pelas cenas. O fluxo protegido recusa caminhos de rede e redirecionamento, verifica o estado antes de cada provedor e antes da promoção. Modificações exigem revisão da autorização. Esse controle depende do operador e de diretórios confiáveis. Nenhum hash de referência pessoal é necessário no recibo da nova modalidade. O processo do operador continua responsável pela segurança das dependências, credenciais herdadas e isolamento nativo.

~~~mermaid
sequenceDiagram
  participant A as Operador
  participant S as Studio
  participant Q as Qwen CUDA
  participant P as Malha OpenGL
  participant F as FFmpeg
  A->>S: Projeto, autorização externa e runtimes
  S->>S: Conferir hashes, prazo e revogação
  S->>Q: Referência, transcrição e roteiro
  Q-->>S: PCM por cena e métricas
  S->>S: Resolver timeline e conferir autorização
  S->>P: Retrato, marcações e intervalos de áudio
  P-->>S: Clipes mudos de 30 fps
  S->>F: Montar a 60 fps e normalizar som
  F-->>S: MP4 para decodificação integral
  S->>S: Verificar recibo e permissão final
  S-->>A: Diretório novo de entrega
~~~

Veja o [contrato dos provedores](../PRESENTER.md) e os [resultados](../STUDIO-RESULTADOS.md).

## ADR 07 · Motor neural opcional

Mantemos o ADR 06 como padrão para projetos existentes. A seleção explícita de [LivePortrait](../NEURAL.md) envia o retrato autorizado e os controles derivados do áudio para um processo CUDA separado. O processo devolve quadros RGB temporários para a composição. A linha do tempo registra revisões de código e pesos, métricas e contagens por cena. O verificador exige as revisões fixadas no manifesto. Uma atualização de modelo requer rever a compatibilidade dos recibos anteriores. A escolha do motor visual preserva o provedor de voz.

## ADR 08 · Sincronização no momento da síntese

Para os dois perfis originais com LivePortrait, o Kokoro fornece tempos sem um segundo reconhecedor. O Studio converte esses tempos em visemas por corte e combina os alvos com o áudio no relógio da cena. O processo CUDA recebe apenas controles numéricos e o retrato. Os demais caminhos mantêm a chamada anterior de narração. Consulte o [contrato e as medições](../NEURAL.md).

## ADR 09 · Animação e medição em processos distintos

Kokoro permanece a fonte de áudio e tempo fonético. A opção LAM transforma uma cópia do áudio em três sinais de controle na CPU. O ajuste dos pontos latentes, a cabeça e as piscadas usam um relógio absoluto, com semente por perfil. A implementação divide as cenas completas em janelas que limitam o espaço temporário. A calibração foi testada com dois retratos sintéticos frontais. O operador ativa o LAM e seleciona o tamanho de lote fora do projeto. O [relatório de produção](../REALISMO.md) descreve as medições e os limites.

~~~mermaid
flowchart LR
  K[Kokoro] -->|PCM 48 kHz| F[Composição]
  K -->|tempos| V[Visemas]
  K -->|cópia 16 kHz| L[LAM CPU]
  L --> V
  V --> M[Movimento por pose]
  M --> G[LivePortrait CUDA]
  P[Retrato autorizado] --> G
  G -->|30 Hz| F
  F -->|1080p60| Q[Verificação técnica]
  Q --> R[Recibo]
  R --> A[MediaPipe offline]
  A --> E[Relatório agregado]
~~~

A [comparação Claire](../A2F.md) permanece externa ao caminho de produção. O uso da rede de geometria não substitui automaticamente os controles ou o retrato.
