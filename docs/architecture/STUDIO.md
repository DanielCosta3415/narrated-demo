# Arquitetura do Narrated Demo Studio 3.1.0

O núcleo 3.1.0 reúne a [captura do plugin](../OPERACAO.md) e a edição no Studio com as vozes Kokoro. A [skill global](../DESKTOP.md) oferece um ponto de entrada por usuário no Windows. A preparação de fotos, a clonagem de voz e a animação neural em GPU são extensões experimentais. Seus ambientes são instalados separadamente. A [CLI](../../studio/__main__.py) e o [guia de uso](../STUDIO.md) descrevem a interface disponível. Os [requisitos](REQUIREMENTS.md) registram também as capacidades ainda em avaliação.

A [versão 3.1.0](../MOVIMENTO-V8.md) inclui [montagem de capítulos sem apresentador](../atlas/capitulos.html) e [revisão perceptual](../atlas/percepcao.html).

| Mapa Archify | Decisões relacionadas |
|---|---|
| [Produção no Studio](../atlas/studio.html) | ADR 01–04, edição e entrega local |
| [Consentimento](../atlas/consentimento.html) e [voz](../atlas/voz.html) | ADR 05 e 07, autorização e isolamento de Qwen |
| [Movimento facial](../atlas/facial.html) e [GPU](../atlas/gpu.html) | ADR 06 e 08–11, relevo, LivePortrait e janelas |
| [Qualidade](../atlas/qualidade.html) | ADR 04 e 10, verificação técnica e medição externa |

## Auditoria e contexto

A [arquitetura vigente](../ARQUITETURA.md) liga a skill do Codex a um runtime Windows versionado. O instalador valida uma geração antes da troca de ponteiro. Playwright e a adaptação de Cutaway registram ações e evidências. Em pipeline.py o roteiro vincula unidades às ações, Kokoro gera fala, schedule define pausas, FFmpeg compõe, validate decodifica e delivery publica uma geração. Essa ordem protege a correspondência entre fala e ação. O cache de fala não representa identidades novas. O esquema de captura não cobre slides, trilhas arbitrárias ou edição de vídeo. Não há servidor de produto obrigatório. GitHub Actions testa a distribuição fora da execução cotidiana.

Leitura inicial do laboratório na base f1ecb02, tag v2.0.0, Windows x64, 16.103 MiB RAM, 434 GB disponíveis na leitura, RTX 4050 Laptop 6.141 MiB driver 621.47. Runtime de ensaio pré-existente com marcador 1.0.0, Python 3.12.10, Node 24.11.0, FFmpeg 9.0.2 e ONNX Runtime 1.30.0. O marcador do runtime não identifica a versão do código. WSL ausente. NVENC H.264 codificou 60 quadros 1080p de testsrc2. Recursos externos são avaliados no [inventário](../research/REPOSITORY-INVENTORY.md). Os [requisitos](REQUIREMENTS.md) definem os critérios de aceite.

## Fluxo implementado no checkout

~~~mermaid
flowchart LR
  Autor --> Codex --> Projeto[JSON local revisável]
  Codex --> Plugin[Plugin 3.1.0]
  Plugin --> Captura[MP4 validado]
  Captura --> Editor
  Projeto --> Editor[CLI Studio e EDL]
  Editor --> Voz[Kokoro, QwenClone ou vetor de teste]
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
  C->>C: preparar slides e conferir mídia
  C->>V: obter fala por cena
  V-->>C: WAV medido
  C->>C: resolver intervalos e legendas
  opt Cenas com retrato
    C->>C: conferir autorização e animar usando PCM
  end
  C->>F: compor por quadro e normalizar áudio
  F-->>D: prévia ou master temporário
  C->>D: decodificar, verificar recibo, reconferir autorização e promover diretório novo
~~~

## Decisões

1. ADR 01. A CLI do Studio e o plugin compartilham a versão 3.1.0, o runtime e funções de mídia, mantendo entradas separadas. O plugin recebe um projeto de captura. O Studio recebe uma lista de cenas. Importar o MP4 como vídeo mudo exige nova narração e não reconstrói as evidências de ações. O ZIP do código inclui a CLI e o plugin. O operador provisiona o runtime e escolhe entre execução direta da CLI e integração global.
2. ADR 02. O Codex prepara um JSON declarativo com schema_version 3 e scenes ordenadas. Cada cena tem id único, kind, text e frames (duração fixa no vídeo, mínima nos demais tipos). slide usa title e body. image e video usam source relativo. Vídeo usa in_frame após normalização a 60 fps. fade opcional não sobrepõe falas. Uma faixa PCM 48 kHz com 800 amostras por quadro, intervalos semiabertos, legenda pela fala medida. Prévia e entrega compartilham EDL. Rejeitar cortes além da fonte e fala que exceda o corte. Exportar em H.264 AAC com escolha explícita de CPU ou NVENC.
3. ADR 03. Dora e Alex usam Kokoro. QwenClone sintetiza em processo isolado por incompatibilidade de dependências. QwenLab aceita somente um vetor sintético fixo. O retrato autorizado é animado a partir do PCM antes da normalização e compressão final. O Studio compõe o vídeo mudo com a faixa de narração. O vínculo por hash identifica arquivos. A comprovação de identidade e de titularidade continua sob responsabilidade do operador. Os ensaios de laboratório usaram referências sintéticas.
4. ADR 04. Projeto e mídias são dados. Rejeitar opções desconhecidas, URLs, travessia e arquivos especiais. Executáveis vêm do runtime confiável escolhido pelo operador. Permitir apenas formatos locais explicitamente identificados, sem shell nem filtros do projeto. Trabalhar em pasta privada, sem troca de entrega antiga. Prazo por subprocesso, sem repetição automática. A promoção exige um destino novo e recibo verificado. Uma interrupção abrupta pode deixar temporários. O cache de fala usa perfil, modelo, banco de vozes e texto. O fluxo protegido recusa retenção e reutilização de fala. O Studio não altera o ponteiro active.json da skill. Risco residual de decodificadores exige arquivos de origem confiável e limites de tamanho e duração.

## Histórico do planejamento inicial

Na etapa inicial, A00 conduziu a análise. Guardian 2.4.4 local coincidiu em VERSION e guardian.py com R02. S02 especifica jornadas, S03 avalia avatar, S09 edição, S26 voz e G01 revisa independentemente. A seleção cobre os limites reais do protótipo. Sem infraestrutura nova, publicação, acesso a contas ou distribuição de pesos. Segurança, privacidade, distribuição e qualidade de produto permanecem obrigações para a integração ampla.

M0–M3 estabelecem baseline, pesquisa amostral, requisitos e esta decisão. M4 introduz o contrato. M5 ensaia voz separada. M6–M7 exercitam cortes e slides. M8 depende de pesos e viabilidade. M9 exige produção mista real. M10 exige instalação limpa e recuperação. M11 exige auditoria do conjunto. São critérios de saída, não declaração de conclusão.


## Decisões da segunda iteração

**ADR 05.** O provedor QwenClone recebe o WAV autorizado, sua transcrição e os textos por um canal local para um processo CPython separado. Os pesos ficam em instalação confiável fora do plugin. Uma única representação da voz atende ao lote, sem gravar o vetor no cache ou no projeto. Cada processo termina antes da composição. Uma falha invalida o lote inteiro. O programa não troca o perfil implicitamente.

**ADR 06.** Adotamos um renderizador local de relevo 3D para testar o retrato animado sem incorporar modelos de licença pendente. O relevo dispensa pesos neurais. OpenGL recebe os centros dos olhos e a linha dos lábios, aplica a textura na malha e anima a mandíbula com dados de áudio. A marcação manual requer foto quadrada frontal. O relevo não inclui sincronização por fonemas, inferência de identidade facial ou suporte qualificado a fotos laterais. Os candidatos neurais de R07 a R24 permanecem nas disposições do inventário.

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

## ADR 08 · Motor neural opcional

Mantemos o ADR 06 como padrão para projetos existentes. A seleção explícita de [LivePortrait](../NEURAL.md) envia o retrato autorizado e os controles derivados do áudio para um processo CUDA separado. O processo devolve quadros RGB temporários para a composição. A linha do tempo registra revisões de código e pesos, métricas e contagens por cena. O verificador exige as revisões fixadas no manifesto. Uma atualização de modelo requer rever a compatibilidade dos recibos anteriores. A escolha do motor visual preserva o provedor de voz.

## ADR 09 · Sincronização no momento da síntese

Para os dois perfis originais com LivePortrait, o Kokoro fornece tempos sem um segundo reconhecedor. O Studio converte esses tempos em visemas por corte e combina os alvos com o áudio no relógio da cena. O processo CUDA recebe apenas controles numéricos e o retrato. Os demais caminhos mantêm a chamada anterior de narração. Consulte o [contrato e as medições](../NEURAL.md).

## ADR 10 · Animação e medição em processos distintos

Para Dora e Alex, Kokoro permanece a fonte de áudio e tempo fonético. Para QwenClone, a voz clonada fornece o sinal acústico sem um relógio de fonemas. A opção LAM transforma uma cópia do áudio em três sinais de controle na CPU. O ajuste dos pontos latentes, a cabeça e as piscadas usam um relógio absoluto, com semente por perfil. A implementação divide as cenas completas em janelas que limitam o espaço temporário. A calibração foi testada com dois retratos sintéticos frontais. O operador ativa o LAM e seleciona o tamanho de lote fora do projeto. O [relatório de produção](../REALISMO.md) descreve as medições e os limites.

~~~mermaid
flowchart LR
  K[Kokoro] -->|PCM 48 kHz| F[Composição]
  K -->|tempos| V[Visemas]
  C[QwenClone] -->|PCM 48 kHz| F
  C -->|cópia 16 kHz| L
  K -->|cópia 16 kHz| L[LAM CPU]
  V --> M[Movimento por pose]
  L -->|opcional| M
  M --> G[LivePortrait CUDA]
  P[Retrato autorizado] --> G
  G -->|30 Hz| F
  F -->|1080p60| Q[Verificação técnica]
  Q --> R[Recibo]
  R --> A[MediaPipe offline]
  A --> E[Relatório agregado]
~~~

A [comparação Claire](../A2F.md) permanece externa ao caminho de produção. O uso da rede de geometria não substitui automaticamente os controles ou o retrato.

## ADR 11 · Versão do movimento independente da versão do produto

O [movimento v7](../MOVIMENTO-V7.md) ajusta a projeção labial por perfil e preserva os [gestos da v6](../MOVIMENTO-V6.md). A timeline permanece no esquema 3. O [verificador do motor](../../studio/neural.py) lê versões de movimento 2 a 7 quando o campo está presente. O [ensaio longo](../../tools/long_qa.py) aceita 4 a 7 e exige o perfil de execução específico do laboratório. A animação é calculada a 30 Hz e a saída composta a 60 fps. Cada janela reúne cenas inteiras com até 1.800 poses no total. O processo verifica a autorização antes de cada janela. Uma falha exige nova produção.

## ADR 12 · Preparação privada e lotes de voz

O [lançador](../../desktop/narrated-demo/run.py) encaminha somente opções explícitas aos preparadores. O [recorte](../../tools/prepare_photo.py) usa o ambiente MediaPipe e o [WAV](../../studio/voice_reference.py) usa a biblioteca padrão. Perfis individuais são entradas do [rascunho local](../../studio/intake.py). Criar o rascunho não ativa a declaração. Os [mapas do Archify](../ARQUITETURA.md) mostram os quatro passos de instalação e preparo.

A síntese preserva o limite de oito falas por processo e admite no máximo três lotes. O custo inclui a recarga dos pesos e do contexto de voz. A verificação soma os tempos e mantém o maior pico de memória, preservando a forma do recibo. Não há persistência de vetores de identidade. Depois da autorização, QwenClone pode orientar LAM sem simular tempos de fonemas. O contrato `qwen-acoustic-lam-v1` verifica margens e continuidade a 48 kHz, inclusive nas cenas sem retrato.
