# Arquitetura local e mapas do Archify

Narrated Demo Studio — AI Video Production, Voice & Virtual Presenters · 14 diagramas de sequência. Para produzir com foto e áudio, siga os mapas de [preparação](REFERENCIAS.md) antes de consultar o de consentimento.

[Início](../README.md) · [Operação do plugin](OPERACAO.md) · [Guia do Studio](STUDIO.md) · [Auditoria documental](DOCUMENTACAO.md)

Na árvore 3.1.0-dev.1, o plugin grava ações no navegador. O Studio aceita um projeto de cenas e reutiliza o runtime e funções do pipeline. As duas rotas produzem vídeo local, com contratos de entrega diferentes. GitHub Actions valida o repositório fora do caminho de produção dos vídeos.

## Qual mapa abrir?

Baixe o checkout e abra o HTML localmente. O JSON na mesma linha é a fonte editável. Para quem usa leitor de tela, a última coluna resume cada fluxo e aponta para a implementação. As setas de recusa indicam onde o fluxo para se a condição falhar. Os passos seguintes pressupõem sucesso.

| Escopo | Visualização | Fonte | Fluxo e ponto de controle |
|---|---|---|---|
| Plugin | [Instalação](atlas/instalacao.html) | [JSON](atlas/instalacao.json) | O [instalador](../plugins/narrated-demo/installer/Install.ps1) valida a geração antes de trocar o ponteiro do runtime. |
| Plugin | [Produção](atlas/producao.html) | [JSON](atlas/producao.json) | Cutaway registra a jornada. O pipeline renderiza e [delivery](../plugins/narrated-demo/skills/narrated-demo/scripts/delivery.py) ativa a geração conferida. |
| Desktop | [Ativação por usuário](atlas/desktop.html) | [JSON](atlas/desktop.json) | O [instalador](../desktop/install.py) testa o pacote antes de trocar a skill. |
| Referências | [Retrato](atlas/foto.html) | [JSON](atlas/foto.json) | O [preparador](../tools/prepare_photo.py) alinha a foto e calcula olhos e boca. |
| Referências | [Áudio](atlas/audio.html) | [JSON](atlas/audio.json) | A [análise do WAV](../studio/voice_reference.py) qualifica o trecho e gera um perfil de voz. |
| Referências | [Rascunho e autorização](atlas/projeto.html) | [JSON](atlas/projeto.json) | A [pré-verificação](../studio/intake.py) lê a decisão do operador antes da produção. |
| Studio | [Composição híbrida](atlas/studio.html) | [JSON](atlas/studio.json) | A [CLI](../studio/__main__.py) prepara as cenas e a fala. A [composição](../studio/visual.py) usa slides, imagens, vídeo e apresentador opcional. |
| Studio | [Consentimento](atlas/consentimento.html) | [JSON](atlas/consentimento.json) | A [verificação](../studio/consent.py) vincula declaração, projeto e insumos. A revogação detectada interrompe o processamento protegido. |
| Studio | [Voz](atlas/voz.html) | [JSON](atlas/voz.json) | Escolha Kokoro ou [QwenClone](../studio/clone.py). O vetor fixo [QwenLab](../studio/synthetic.py) tem contrato experimental próprio e fica fora das duas rotas do diagrama. |
| Studio | [Expressão facial](atlas/facial.html) | [JSON](atlas/facial.json) | Os [visemas](../studio/visemes.py) vêm do Kokoro temporizado. O [LAM](../studio/lam.py) opcional processa uma cópia da fala na CPU e permite alinhamento acústico com QwenClone. |
| Studio | [GPU e janelas](atlas/gpu.html) | [JSON](atlas/gpu.json) | O [coordenador](../studio/neural.py) divide cenas inteiras. O [processo CUDA](../studio/portrait_worker.py) executa LivePortrait e aplica o [movimento v8](MOVIMENTO-V8.md). O mapa mostra a opção NVENC. |
| Studio | [Verificação](atlas/qualidade.html) | [JSON](atlas/qualidade.json) | A CLI valida as trilhas e o recibo. [MediaPipe](../tools/face_qa.py) e a [verificação de duração](../tools/long_qa.py) são ensaios separados. |
| Studio | [Capítulos](atlas/capitulos.html) | [JSON](atlas/capitulos.json) | A [montagem](../studio/chapters.py) verifica as entregas Kokoro e recalcula legendas em amostras. |
| Revisão | [Percepção](atlas/percepcao.html) | [JSON](atlas/percepcao.json) | O [painel P01](../tools/review.html) permite comparar localmente dois vídeos ou testar um deslocamento cego. |

## Onde ficam os resultados do Studio?

A [linha do tempo](architecture/STUDIO.md) é montada em uma pasta temporária. Na rota neural, a animação usa 30 poses por segundo e o vídeo final sai a 60 fps. Os gestos da [v6](MOVIMENTO-V6.md) acompanham a intensidade da fala. A [v7](MOVIMENTO-V7.md) altera a profundidade dos lábios. Os mediadores de voz e o renderizador neural dependem dos ambientes escolhidos pelo operador.

Após montar o MP4, a CLI verifica os fluxos, grava o projeto, a linha do tempo, o QA, SRT, VTT e o recibo. Confere o recibo e revalida as permissões antes de renomear a pasta. O destino deve ser novo. Em caso de falha, preserve as entregas anteriores e escolha um novo destino para repetir. O [guia operacional](STUDIO.md) detalha as opções de áudio. A instalação e o restante desta página descrevem o plugin.

## Plugin 3.0.0

O plugin coordena programas locais. O autor escolhe uma jornada, registra a tela e escreve o que cada ação demonstra. A gravação fornece a sequência visual. O roteiro determina a ordem das cenas e a duração das pausas. O resultado pode mostrar apenas o que a captura sustenta.

## Como o runtime fica disponível?

Abra o [mapa de instalação](atlas/instalacao.html) em um navegador local ou acompanhe as etapas abaixo. No GitHub, o HTML pode aparecer como código.

1. [Install.cmd](../Install.cmd) chama o PowerShell do checkout. O [instalador do plugin](../plugins/narrated-demo/installer/Install.ps1) também funciona dentro do pacote. A integração Codex é instalada separadamente.
2. [Common.ps1](../plugins/narrated-demo/installer/Common.ps1) confere caminhos e marcador de propriedade. Antes de criar a geração, o instalador abre uma trava exclusiva ao lado da raiz. Reparo, rollback e arquivamento usam a mesma trava, inclusive durante o deslocamento da pasta. O instalador prepara uma geração em `versions`. Downloads diretos têm hashes esperados. uv prepara Python e npm instala o conjunto do lock. Playwright obtém Chromium.
3. A geração recebe seu próprio `runtime.json`. [doctor](../plugins/narrated-demo/app/runtime.py) examina versões, arquivos, hashes, módulos e presença do navegador. Um erro impede a ativação normal. O [diagnóstico nativo](../plugins/narrated-demo/skills/narrated-demo/scripts/native_runtime.py) confere a origem do ONNX Runtime e a versão 1.30.0. Esse diagnóstico não reproduz o vídeo.
4. Havendo configuração ativa, o instalador a copia para `previous-runtime.json` e grava o novo ponteiro da raiz. [Rollback](../plugins/narrated-demo/installer/Maintain.ps1) retesta a configuração anterior com o diagnóstico atual. Não alterna livremente entre todas as gerações. Uninstall arquiva a pasta.
5. O [autoteste](../plugins/narrated-demo/app/self_test.py) inicia a etapa audiovisual separadamente. Uma falha aqui pode ocorrer depois da ativação.

## Como uma ação se transforma em vídeo?

O [mapa de produção](atlas/producao.html) mostra a sequência de sucesso. Estes são os pontos para investigar desvios.

| Etapa | Entrada e responsável | O que conferir ao sair |
|---|---|---|
| Planejamento | O autor prepara o [plano](../plugins/narrated-demo/skills/narrated-demo/scripts/cutaway/plan.mjs) com URL, seletores, ações e expectativas. | Escopo autorizado, dados fictícios e estado inicial reproduzível. |
| Interface | A [página de teste](../plugins/narrated-demo/skills/narrated-demo/assets/fixture.html) exige descrição. Ao salvar, altera o texto da página. | Um pedido fictício visível comprova mudança no DOM. A página não grava pedidos em servidor. |
| Captura | [capture.mjs](../plugins/narrated-demo/skills/narrated-demo/scripts/capture.mjs) carrega [record.mjs](../plugins/narrated-demo/skills/narrated-demo/scripts/cutaway/capture/record.mjs). Playwright conduz Chromium e o protocolo de depuração captura a tela. | PNGs e recording/timeline.json com version 1, passos, pontos, tempos e status complete. Conferir o resultado de cada expectativa. |
| Roteiro | [configure.py](../plugins/narrated-demo/app/configure.py) resolve caminhos. O autor associa índices de passos às falas e evidências em [unidades](../plugins/narrated-demo/skills/narrated-demo/references/contracts.md). | Revisar nomes, pronúncia, voz, cobertura e resultado. Configuração gerada começa com coverage vazio. |
| Exclusão mútua | [delivery.py](../plugins/narrated-demo/skills/narrated-demo/scripts/delivery.py) reserva build.lock no diretório da voz. | Outro build no mesmo destino é recusado enquanto a trava estiver em uso. |
| Composição | [pipeline.py](../plugins/narrated-demo/skills/narrated-demo/scripts/pipeline.py) normaliza movimentos, sintetiza WAV com Kokoro, agenda pausas e monta o cursor. FFmpeg codifica e combina vídeo, áudio e legendas. | timeline.json de saída usa schema_version 1. Os 60 quadros por segundo são da saída. A captura original tem cadência variável. |
| Conferência | validate decodifica, mede volume, confere tempos e cadência. [review.py](../plugins/narrated-demo/skills/narrated-demo/scripts/review.py) extrai duas amostras por unidade. | A composição ocorre em work. Após conferir áudio e vídeo, o pipeline copia a entrega para uma geração, confere os hashes e substitui active.json. A revisão confere novamente a geração antes de extrair imagens. Ouvir as falas e conferir o estado final antes de aprovar. |

### O que ocorre se faltar espaço ou o processo parar?

Até a troca de active.json, os consumidores continuam lendo a geração anterior. Se uma gravação falhar, pode restar uma pasta sem referência. O diretório work é reutilizável. Os caminhos de áudio dentro da timeline descrevem arquivos intermediários. Para recuperar a entrega, preserve a pasta da geração completa, o ponteiro e a configuração da execução no caminho original. A troca local entre processos não protege contra defeito físico do disco ou edição manual.

A CLI de atualização e os renderizadores JS incluídos em Cutaway ficam fora da execução normal acima. O plugin não oferece API HTTP, banco de dados ou painel web próprio. O aplicativo mostrado pode ter todos esses componentes, mas exige uma auditoria separada.

## Como atualizar os mapas?

Edite os JSONs ao alterar o fluxo. Confira a direção das setas, o tratamento de falha e o destino dos artefatos no código. Use a [distribuição completa do Archify 3.4.0](../THIRD_PARTY.md) na revisão 61a8366. Na raiz do checkout, defina `$archify` com o caminho de `archify/bin/archify.mjs`. O visualizador já está nos HTMLs. Não há dependência de Archify para gerar um vídeo.

~~~powershell
foreach ($fonte in Get-ChildItem -LiteralPath docs/atlas -Filter '*.json' -File) {
    $html = [IO.Path]::ChangeExtension($fonte.FullName, '.html')
    node $archify validate sequence $fonte.FullName
    if ($LASTEXITCODE) { throw 'Mapa inválido' }
    node $archify render sequence $fonte.FullName $html
    if ($LASTEXITCODE) { throw 'Falha ao gerar HTML' }
}
python tools/check_docs.py
if ($LASTEXITCODE) { throw 'Revisar documentação' }
~~~

Abra cada HTML localmente, inclusive sem rede. Preserve os avisos de terceiros em docs/atlas. A [rotina de manutenção](DOCUMENTACAO.md) explica como regenerar o inventário depois das alterações.
