# Narrated Demo Studio 3.1.0-dev.1 · Fase A

Esta árvore de desenvolvimento parte da [release 3.0.0](https://github.com/DanielCosta3415/narrated-demo/releases/tag/v3.0.0). As opções novas exigem o código local. A instalação pública continua independente. Os ensaios usam personagens fictícios e uma voz eSpeak. A Fase B, com identidade humana, permanece fora do escopo.

[Mapas Archify](ARQUITETURA.md) · [Preparar referências](REFERENCIAS.md) · [Requisitos P01](architecture/REQUIREMENTS.md) · [Movimento anterior](MOVIMENTO-V7.md)

## Decisões e limites dos motores

| Componente | Decisão para a Fase A |
|---|---|
| [Kokoro](https://github.com/hexgrad/kokoro) | Preservar pf_dora e pm_alex. A [validação](../studio/original.py) fixa modelo, banco, perfis, idioma, ritmo e parâmetros de pausa. O relógio de tokens vem do motor local. |
| [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) | Manter síntese com áudio e texto da referência. Nenhum perfil original é trocado por clonagem. O motor não fornece aqui tempos de fonemas. |
| [LivePortrait](https://github.com/KlingAIResearch/LivePortrait) e [LAM](https://github.com/aigc3d/LAM_Audio2Expression) | Manter aplicação local das expressões a partir do áudio. O LAM fornece controles de expressão. A calibração e a projeção no retrato pertencem ao Studio. |
| [NVIDIA Audio2Face-3D](https://github.com/NVIDIA/Audio2Face-3D-SDK) | Manter Claire como instrumento de comparação de resposta. A [sonda](../tools/claire_probe.py) usa ONNX na CPU. Uma correlação temporal não valida a conversão entre geometrias nem justifica substituir o renderizador. |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) e [Montreal Forced Aligner](https://github.com/MontrealCorpusTools/Montreal-Forced-Aligner) | Tempos de palavras não resolvem sozinhos os contatos labiais. Um alinhador dedicado exigiria validar dicionário, modelo acústico e distribuição. Para esta iteração, comparar um estimador local com a rota acústica. |

A pesquisa orienta decisões de arquitetura. Os pesos e runtimes continuam externos. Verifique a [procedência](../THIRD_PARTY.md) antes de preparar outros ambientes. Nenhuma dependência neural é baixada pelo fluxo.

## Referências e fala

Execute na raiz do checkout com o Python 3.12 do runtime preparado e substitua os nomes de exemplo por caminhos absolutos em uma pasta privada fora do Git. Defina `$runtime` com o caminho absoluto do runtime.json. A configuração do runtime deve ser confiável. O [preparo de voz](../studio/voice_reference.py) preserva o comando manual. Para selecionar entre trechos transcritos, forneça um JSON UTF-8 com o SHA-256 do WAV inteiro e intervalos de 3 a 15 segundos em ordem, sem sobreposição. Use o texto exato de cada intervalo. O exemplo é ilustrativo.

~~~json
{
  "source_sha256": "<64 dígitos hexadecimais do arquivo completo>",
  "segments": [
    {"start_ms": 0, "end_ms": 4500, "text": "Este é um teste de voz artificial."},
    {"start_ms": 5200, "end_ms": 9800, "text": "Agora vamos conferir o segundo trecho."}
  ]
}
~~~

~~~powershell
$rt = Get-Content $runtime -Raw | ConvertFrom-Json
& $rt.python -B -m studio.voice_reference fala.wav --auto --transcript trechos.json --out perfil-novo
& $rt.python -B -m studio.pronunciation projeto.json --lexicon lexico.json
~~~

A seleção avalia saturação, energia, atividade e contraste entre janelas. O índice em quality.json começa em zero. Não há reconhecimento da fala nem medição direta da relação sinal-ruído. O [léxico](../studio/pronunciation.py) recebe um objeto como `{"API":"a pê i","3,14":"três vírgula catorze"}` e imprime propostas privadas. Revise antes de alterar qualquer roteiro. Alterar texto invalida a autorização vinculada ao projeto.

O [preparo de foto](../tools/prepare_photo.py) gera também portrait-quality.json. Examine resolução, exposição, margem e inclinação antes de autorizar. Uma lista vazia de alertas não certifica fidelidade facial. O PNG e o perfil com coordenadas permanecem privados. O [rascunho](../studio/intake.py) continua inativo até decisão específica.

## Movimento e memória

A [v8](../studio/visemes.py) prepara vogais arredondadas até 75 ms antes, em consoantes neutras contíguas. A [suavização após LAM](../studio/neural.py) protege pausas, fechamento e contato em /f/ e /v/. A [animação](../studio/portrait_worker.py) preserva a calibração de projeção v7 e modula olhar, cabeça e assimetria de sobrancelhas com a ênfase. Os controles são deslocamentos estimados na imagem.

A rota padrão de QwenClone com LAM continua acústica. O ensaio opcional `--estimate-visemes` exige QwenClone, LivePortrait e LAM. O [estimador](../studio/estimated.py) usa o mesmo texto sintetizado com Kokoro pf_dora somente como guia em memória. Alinha energias espectrais em passos de 20 ms por DTW e transfere classes ao relógio do áudio Qwen. O guia não é misturado na trilha. A linha do tempo distingue `qwen-estimated-dtw-v1`, `qwen-acoustic-lam-v1` e `kokoro-visemes-v1`. Durações incompatíveis ou intervalos inválidos interrompem o ensaio. Não há comprovação de precisão fonética com esse método.

No lançador de desenvolvimento, use os [comandos de autorização](REFERENCIAS.md) e acrescente `--estimate-visemes` só ao render que combina `--clone --avatar liveportrait --lam`. Na CLI direta, forneça os quatro ambientes de inferência conforme o [guia neural](NEURAL.md) e o [guia de voz](PRESENTER.md). A opção não muda o texto nem a referência.

O lote padrão começa com duas poses. Se o processo CUDA sinalizar memória insuficiente durante a inferência, o Studio descarta os RGB parciais, verifica a autorização, abre um processo novo e tenta uma pose. As janelas seguintes mantêm o lote menor. Falhas de configuração, prazos excedidos e lotes explicitamente solicitados não disparam troca automática. Consulte neural.metrics.window_batches e o mínimo em neural.motion.batch. Cada janela tem até 1.800 poses e prazo de 600 s. Material protegido não admite cache durável de fala.

## Capítulos e recuperação

A [montagem](../studio/chapters.py) aceita de 2 a 60 entregas confiáveis sem apresentador, com Kokoro, mesma resolução, formato de pixels e codificador. Cada projeto mantém o limite de 24 cenas e 300 segundos. O total montado pode chegar a 3.600 segundos. Não use vídeos de terceiros ou recibos sem procedência. Um hash local não autentica o autor.

~~~powershell
& $rt.python -B -m studio.chapters --runtime $runtime --out livro capitulo1 capitulo2
& $rt.python -B -m studio.chapters --verify livro
~~~

Após interrupção, mantenha os capítulos completos, renderize os ausentes e repita a montagem em pasta nova. A montagem copia vídeo sem recodificação, reconstrói o áudio sobre PCM mono a 48 kHz, descarta sobras de AAC e desloca as legendas. Só ativa o diretório após conferir o MP4 e book.json. A verificação posterior confere os hashes e a associação ao QA salvo. Ela não refaz a decodificação. O prazo de cada etapa de validação da montagem é de 900 s. A recuperação ocorre entre capítulos, sem retomar uma inferência neural parcial.

## Revisão offline

Abra o [painel P01](../tools/review.html) localmente. Escolha dois clipes comparáveis e selecione a faixa que deseja avaliar. Em controle cego use um clipe, escute a faixa comum e identifique a imagem adiantada em 240 ms. Registre começo, meio, fim e transições. Após um salto ou troca, aguarde pelo menos 250 ms de reprodução sincronizada. O relógio do navegador não é uma referência de precisão por quadro. Guarde o JSON exportado junto dos hashes dos clipes, separadamente das mídias privadas.

Para comparar relatórios MediaPipe, mantenha o relatório de cada pasta em um arquivo vizinho com sufixo -face.json. Use `python -B -m tools.motion_compare --v7 antiga --v8 nova --out comparacao.json`. [O comparador](../tools/motion_compare.py) limita diferenças às classes completamente detectadas. Confira também origem das fotos, PCM, transições e perfil. Contagens não estabelecem preferência humana.

## Instalação

Use `python -I -B desktop/assets.py .. --check` no layout local de [laboratórios preparados](DESKTOP.md). A pré-verificação inspeciona estrutura e espaço sem copiar. O retorno 1 indica destino ocupado ou espaço insuficiente. O retorno 2 indica erro de entrada ou estrutura. A importação sem --check só admite destino novo, com estágio separado. O instalador antecipa a recusa de caminhos longos no Windows. Preserve qualquer instalação anterior. A verificação de estrutura não substitui doctor nem valida direitos de distribuição.

## Evidências locais da Fase A

Desenvolvimento 3.1.0-dev.1 iniciado no checkpoint 55, base Git `3c4c454`. Windows x64, RTX 4050 Laptop, driver 621.47. A mídia e as declarações de ensaio ficam fora do repositório.

### Ensaios e critérios

| Ensaio | Quadros a 60 fps | Rosto detectado | LUFS | dBTP | Prefixo SHA-256 do MP4 |
|---|---:|---:|---:|---:|---|
| Alexshort | 839 | 418/420 | -16.62 | -1.49 | `85973c62fcc362cd` |
| Dorashort | 836 | 417/419 | -16.60 | -1.49 | `f69fc753cf5d7d60` |
| Cloneshort | 395 | 88/88 | -16.06 | -2.25 | `e8061b13895d37dc` |
| DTWfinal | 395 | 88/88 | -16.06 | -2.25 | `9e8fc3a3336f9b41` |
| Alexlong | 10800 | 5400/5400 | -16.80 | -1.42 | `e1d29f96cdf431b3` |
| Doralong | 18000 | 9000/9000 | -16.78 | -1.41 | `a8659704b2a296fd` |
| book10 | 36000 | Sem retrato | -16.79 | -1.38 | `fbe2d2f9db71c2cc` |
| book15 | 54000 | Sem retrato | -16.78 | -1.38 | `dc7f2c9b3d642d05` |
| book30 | 108000 | Sem retrato | -16.78 | -1.38 | `5e12db8af4189a64` |
| book60 | 216000 | Sem retrato | -16.78 | -1.38 | `6076fee47cf6f903` |

Cada linha passou na decodificação, cadência, limites das trilhas, loudness e verificação dos arquivos no recibo. Os prefixos servem apenas para localizar o ensaio. Os recibos privados contêm o SHA-256 integral. As revisões ocorreram incrementalmente. O clipe Alexshort foi gerado antes da adição do histórico de lotes. A rota DTWfinal inclui a correção da âncora de fim de áudio.

- **Alex e Dora.** Kokoro original com perfis pm_alex e pf_dora, velocidade 1 e hashes aprovados. Vídeos longos em 1920 × 1080, 180 e 300 segundos, 15 e 20 cenas respectivamente. O LivePortrait processou 3 e 5 janelas de duas poses por lote. Picos de alocação PyTorch de 1.617,82 e 1.617,94 MiB. Os valores medem o processo, não o total da GPU. A recuperação de memória foi simulada por testes de falha e revogação. Não ocorreu esgotamento real nesses vídeos.
- **Movimento.** A comparação em relação à v7 considera classes com cobertura completa. Nas amostras curtas, 15 poses arredondadas por personagem, a média de mouthPucker foi de 0,361 para 0,496 em Alex e de 0,137 para 0,443 em Dora. Nos ensaios de 180 e 300 segundos, as médias passaram de 0,250 para 0,345 em Alex e de 0,108 para 0,341 em Dora. As faixas PCM dos pares curtos entre versões diferiram. Recibos antigos não vinculam o recorte facial à imagem original. Atribuição causal e preferência humana permanecem sem verificação.
- **Comparação de motores.** A sonda local de Claire e LAM sobre o mesmo áudio de cada vídeo curto encontrou correlação de resposta de 0,699 para Alex e 0,658 para Dora. São espaços distintos de expressão, com 169 e 52 dimensões. Não há critério de superioridade baseado nessa correlação.
- **Referência sintética.** O seletor descartou um trecho silencioso e reteve a fala eSpeak entre dois candidatos. Os dois retratos fictícios produziram relatórios de triagem sem alerta. O modo Qwen acústico e o ensaio DTW com 53 visemas estimados tiveram áudio decodificado idêntico em PCM16 mono a 48 kHz, SHA-256 `06d9806e1855d1d8f2559fbfe811e0fc286680035e543be3e3294553aad357e2`. O retrato do ensaio Qwen é um insumo de laboratório. Os perfis da Dora e do Alex continuam separados. As cinco declarações sintéticas foram revogadas e os cinco novos preflights recusados.
- **Duração e retomada.** Cada montagem book usa o mesmo capítulo de slides de 300 segundos da Dora, repetido 2, 3, 6 ou 12 vezes, em 960 × 540. A cobertura mede montagem e continuidade. O limite de inferência neural por projeto continua em cinco minutos. O verificador rejeita capítulos protegidos. O painel P01 foi testado em navegador offline com correção de seleção de áudio e bloqueio de avaliações sem reprodução.
- **Instalação.** Em perfil Windows temporário, a pré-verificação e a importação offline percorreram 34.416 arquivos, cerca de 13,36 GB lógicos. Ativação extended, diagnóstico, verificação de vídeo e capítulos, nova montagem, seleção de voz e desinstalação passaram. A instalação global 3.0.0 permaneceu intacta. Um computador sem os laboratórios pré-preparados ainda precisará obtê-los separadamente.

### Revisão e continuidade

A00 coordenou a entrega local. S08 implementou movimento e comparação, S26 cuidou de referência e pronúncia, S05 do painel, e o especialista Windows da importação. G01 revisou as mudanças separadamente. Corrigimos a avaliação de voz com faixa incompatível, a validação de histórico de lotes e o último intervalo parcial do DTW. A revisão de documentação e mapas cobre fontes e HTML. A instalação isolada utilizou a árvore antes da inclusão deste relatório.

Na rodada local, 225 testes passaram, sem omissões. Foram 170 no padrão test_*3.py, 10 do Desktop, 6 de documentação e 39 de distribuição, entrega, pipeline, captura e mídia. Os 14 diagramas passaram pelo Archify e pelo teste de interação offline no Chromium. O Chrome abriu os seis vídeos da galeria de laboratório e reproduziu o comparativo P01 de Alex. Os testes de reprodução não substituem o julgamento de um avaliador.

Não há aceite perceptual P01, validação de identidade humana, publicação, teste em hardware alternativo ou alteração da versão instalada. Uma sessão humana de comparação deve registrar os defeitos com instante e impacto, inclusive pausas, fechamento labial, movimentos dos olhos e continuidade.
