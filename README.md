# Narrated Demo

Consulte a [recalibração labial e os ensaios de três e cinco minutos da v7](docs/MOVIMENTO-V7.md).

Consulte a [prévia v6 de microexpressões e gestos guiados pela fala](docs/MOVIMENTO-V6.md).

Veja a [calibração do arredondamento dos lábios e das expressões na v5](docs/MOVIMENTO-V5.md).

Consulte os [ensaios de três e cinco minutos com movimento v4](docs/ENSAIOS-LONGOS.md).

Na prévia 3.0.0, [realismo facial, LAM e medição com MediaPipe](docs/REALISMO.md) estão disponíveis para os perfis originais da Dora e do Alex.

Na prévia Windows, [Dora e Alex usam as vozes originais com retratos neurais opcionais](docs/NEURAL.md).

Tutoriais de software com gravação Cutaway, cursor visível, narração local em português com Dora ou Alex e saída 1080p/60 FPS. A integração com Codex auxilia na elaboração do roteiro e na revisão das evidências; não exige chave de uma API de síntese.

A [prévia local do Studio 3.0.0](docs/STUDIO.md) combina slides e trechos de vídeo em uma linha do tempo editável. O módulo de [voz por referência e retrato animado](docs/PRESENTER.md) funciona no checkout com referências sintéticas e ambientes separados. A prévia ainda está em desenvolvimento.

## Por onde começar?

| Objetivo | Guia |
|---|---|
| Executar o primeiro tutorial com dados fictícios | [Operação no Windows](docs/OPERACAO.md) |
| Entender como o vídeo é produzido | [Arquitetura e mapas do Archify](docs/ARQUITETURA.md) |
| Escrever falas com evidências | [Contratos da skill](plugins/narrated-demo/skills/narrated-demo/references/contracts.md) |
| Conferir limitações antes de entregar | [Auditoria](docs/AUDITORIA.md) e [validações por versão](docs/VALIDATION.md) |
| Preparar uma distribuição | [Critérios de liberação](docs/RELEASE.md), [segurança](SECURITY.md) e [terceiros](THIRD_PARTY.md) |

O exemplo de pedidos roda no navegador e altera somente a página. Para gravar seu aplicativo, prepare um ambiente autorizado e um roteiro próprio. A duração de cada cena cobre a ação inteira e as falas. Cada build bem-sucedido ativa uma geração nova. Veja [como encontrar o MP4 e verificar os hashes](docs/OPERACAO.md).

## Estado da distribuição

A [versão 2.0.0 para Windows x64](https://github.com/DanielCosta3415/narrated-demo/releases/tag/v2.0.0) inclui as [13 correções da auditoria](docs/CORRECOES.md). O plugin é distribuído pelo marketplace deste repositório. Confira os [critérios de liberação](docs/RELEASE.md) e as [evidências por versão](docs/VALIDATION.md).

**Migração da 1.0.0** — Preserve os vídeos e as configurações anteriores. Quem lia `final.mp4` diretamente na raiz da saída deve consultar `active.json` e abrir `generations/<generation>/final.mp4`. A revisão exige um manifesto v2. Para revisar uma entrega antiga no novo formato, gere uma nova saída a partir da captura e do roteiro originais. A captura agora aceita somente desktop.

## Instalação

Baixe o código, extraia e execute `Install.cmd`. O instalador solicita confirmação, baixa dependências em uma pasta própria e não altera o PATH global. Requer internet, espaço para Chromium/modelos e autorização para executar os componentes. Downloads podem levar vários minutos.

A instalação automática não elimina as permissões do ambiente, a necessidade de acesso ao aplicativo demonstrado ou a revisão humana do vídeo. Não envie dados reais de clientes para os exemplos.

Para instalar a integração em uma versão do Codex que suporte plugins:

```powershell
codex plugin marketplace add DanielCosta3415/narrated-demo --ref v2.0.0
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
