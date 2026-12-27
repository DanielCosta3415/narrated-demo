# Narrated Demo Studio — AI Video Production, Voice & Virtual Presenters

Grave uma jornada no navegador, monte um vídeo com slides ou anime um apresentador com narração em português no Windows x64. Narrated Demo Studio é o nome curto. O repositório e o comando `$narrated-demo` mantêm o identificador original. O processamento é local. Dora e Alex usam o Kokoro sem chave de API de voz. A gravação, o roteiro e a revisão continuam sob o controle do autor.

Para usar em qualquer projeto no Windows, consulte a [integração global do Codex Desktop](docs/DESKTOP.md) com a skill `$narrated-demo`.

## Qual fluxo usar?

| Objetivo | Ponto de partida | Onde abrir o vídeo |
|---|---|---|
| Gravar uma jornada no navegador com o Codex | [Plugin estável 3.0.0](docs/OPERACAO.md), com Cutaway e cursor visível | Consulte `active.json` e abra a geração selecionada |
| Combinar slides, PNG e trechos de MP4 | [Studio 3.0.0](docs/STUDIO.md), via CLI no checkout | Abra `final.mp4` na nova pasta de saída |
| Adicionar retrato ou voz por referência | [Preparar voz e foto](docs/REFERENCIAS.md), [autorizações](docs/PRESENTER.md) e [ambiente neural](docs/NEURAL.md) | Revise o vídeo e as legendas antes de compartilhar |

O desenvolvimento local **3.1.0-dev.1** inclui [movimento v8, capítulos e revisão P01](docs/MOVIMENTO-V8.md). A release pública permanece na 3.0.0.

A versão [v7 do movimento facial](docs/MOVIMENTO-V7.md) ajusta o arredondamento dos lábios e mantém os gestos guiados pela fala da [v6](docs/MOVIMENTO-V6.md). Esses números identificam a animação. O ZIP inclui o Studio e a [skill global](docs/DESKTOP.md). Os modelos experimentais são opcionais e ficam fora da distribuição.

## Guias e evidências

- [Arquitetura e doze mapas Archify](docs/ARQUITETURA.md) · [Decisões do Studio](docs/architecture/STUDIO.md) · [Requisitos](docs/architecture/REQUIREMENTS.md)
- [Contratos da skill](plugins/narrated-demo/skills/narrated-demo/references/contracts.md) · [Resultados do Studio](docs/STUDIO-RESULTADOS.md) · [Validações da distribuição](docs/VALIDATION.md)
- [Auditoria documental e manutenção](docs/DOCUMENTACAO.md) · [Inventário atual](docs/inventario.csv) · [Pesquisa de 25 projetos](docs/research/REPOSITORY-INVENTORY.md)
- [Histórico](CHANGELOG.md) · [Critérios de liberação](docs/RELEASE.md) · [Segurança](SECURITY.md) · [Terceiros](THIRD_PARTY.md)

O exemplo de pedidos altera apenas a página de demonstração. Para testar um aplicativo real, use um ambiente autorizado e dados de teste.

## Estado da distribuição

A [versão 3.0.0 para Windows x64](https://github.com/DanielCosta3415/narrated-demo/releases/tag/v3.0.0) inclui as [13 correções da auditoria](docs/CORRECOES.md). O plugin é distribuído pelo marketplace deste repositório. Confira os [critérios de liberação](docs/RELEASE.md) e as [evidências por versão](docs/VALIDATION.md).

**Migração da 1.0.0** — Preserve os vídeos e as configurações anteriores. Quem lia `final.mp4` diretamente na raiz da saída deve consultar `active.json` e abrir `generations/<generation>/final.mp4`. A revisão exige um manifesto v2. Para revisar uma entrega antiga no novo formato, gere uma nova saída a partir da captura e do roteiro originais. A captura agora aceita somente desktop.

## Instalação

Baixe o código, extraia e execute `Install.cmd`. O instalador solicita confirmação, baixa dependências em uma pasta própria e não altera o PATH global. Requer internet, espaço para Chromium/modelos e autorização para executar os componentes. Downloads podem levar vários minutos.

A instalação automática não elimina as permissões do ambiente, a necessidade de acesso ao aplicativo demonstrado ou a revisão humana do vídeo. Não envie dados reais de clientes para os exemplos.

Para instalar a integração em uma versão do Codex que suporte plugins:

```powershell
codex plugin marketplace add DanielCosta3415/narrated-demo --ref v3.0.0
codex plugin add narrated-demo@narrated-demo
```

Abra um novo chat e peça a configuração do Narrated Demo. O agente deve obter sua autorização antes de baixar e instalar o runtime. Caso sua versão não suporte plugins, a pasta da skill oferece os contratos para uso manual. Mantenha a árvore completa do plugin para usar app, dependências e instalador; outros agentes precisam suportar o formato SKILL.md e a execução local. Não há promessa de compatibilidade universal.

## Uso com Codex

A skill está em `plugins/narrated-demo/skills/narrated-demo`. Solicite um tutorial informando a URL local, o escopo e a voz desejada. O agente prepara os arquivos de captura e roteiro conforme os contratos da skill. O runtime isolado fica em `%LOCALAPPDATA%/NarratedDemo/runtime`.

Após instalar, o agente pode executar o `pipeline.py` com o Python do runtime e preencher os caminhos a partir de `runtime.json`. As validações técnicas não substituem a audição e a revisão visual. Não há publicação automática dos vídeos.

Para repetir o teste local, no checkout extraído:

```powershell
$runtimeFile = "$env:LOCALAPPDATA/NarratedDemo/runtime/runtime.json"
$runtime = Get-Content -LiteralPath $runtimeFile -Raw | ConvertFrom-Json
$saida = Join-Path $env:TEMP ("narrated-" + [guid]::NewGuid().ToString("N"))
& $runtime.python tests/self_test.py $runtimeFile $saida
if ($LASTEXITCODE) { throw "Falha no autoteste" }
$saida
```

O plugin inclui instalador, diagnóstico e teste: a configuração pelo Codex não precisa de outro clone. Para atualizar, instale a versão escolhida do plugin e execute seu setup. O instalador prepara uma geração nova; só ativa a configuração após o diagnóstico. A geração anterior permanece intacta. Reexecutar o instalador repara as dependências em outra geração, não sobrescreve o ambiente em uso.

Manutenção (sempre confirme o destino antes de executar):

```powershell
./installer/Maintain.ps1 -Action Rollback -ConfirmAction
./installer/Maintain.ps1 -Action Uninstall -ConfirmAction
```

O rollback verifica a geração anterior antes de ativá-la. A desinstalação renomeia a pasta própria para um arquivo recuperável, preservando todos os seus arquivos; remova/desative o plugin separadamente no Codex. Não há exclusão automática nem limpeza das gerações antigas. Na migração da beta sem marcador, mantenha aquela pasta intacta e escolha um novo destino vazio; não force adoção de diretórios.

Windows 11 x64 local e Windows Server x64 em runner independente são os ambientes de teste. macOS, Linux e ARM não fazem parte desta distribuição. Use uma pasta local sem junctions. Caminhos UNC não são aceitos. Execute uma manutenção de cada vez. Sem assinatura Authenticode: o Windows pode solicitar confirmação. Verifique os hashes do pacote; eles comprovam integridade, não substituem uma assinatura de identidade.

## Licenças

Código novo: MIT. Cutaway mantém sua licença MIT. Modelos, vozes, Chromium, FFmpeg e bibliotecas têm termos próprios; consulte `THIRD_PARTY.md`. Não são distribuídos executáveis nem pesos neste repositório.
