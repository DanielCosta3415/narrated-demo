# Correções posteriores à 1.0.0

A evolução dos controles de voz, imagem e autorização aparece no [histórico do Studio](../CHANGELOG.md) e no [fluxo de referências](REFERENCIAS.md).

[Início](../README.md) · [Auditoria de origem](AUDITORIA.md) · [Operação](OPERACAO.md) · [Mapas atuais](ARQUITETURA.md) · [Ensaios posteriores do Studio](MOVIMENTO-V7.md)

Correções da versão 2.0.0, avaliadas localmente em 26/12/2026 sobre `224dfc6d3d0387213ebd8b486c728681b5411dbe`. Os resultados abaixo identificam a árvore revisada. A tag v1.0.0 identifica a base anterior.

## O que mudou para quem gera um vídeo?

- Procure a entrega em `generations/<id>` usando o campo generation de `active.json` na raiz de saída. O [guia de operação](OPERACAO.md) mostra os comandos. Uma execução interrompida não promove a pasta work.
- Guarde a configuração usada no build. validate e review exigem os mesmos valores resolvidos. Mesmo no modo de revisão, não edite o campo mode só para executar outro comando.
- A captura está limitada a desktop. Use um diretório inexistente para cada autoteste. Uma nova geração de vídeo pode reutilizar uma captura e o cache.
- Os exemplos de pagamentos ou pedidos devem distinguir confirmação na tela e persistência. A página de teste demonstra apenas a confirmação local.

## Como cada achado foi verificado?

| ID | Implementação | Controle executado |
|---|---|---|
| A1 | schedule considera o fim da ação e o fim das falas antes da margem. | Teste de 10 s e renderização real com marcador branco no fim, inclusive com apenas before ou during. O quadro final manteve o marcador. |
| A2 | [delivery.py](../plugins/narrated-demo/skills/narrated-demo/scripts/delivery.py) usa trava por destino, geração exclusiva e troca do ponteiro após verificação. | Falha após schedule, erro de cópia simulando falta de espaço, QA divergente e segunda tentativa de obter a trava. A geração anterior continuou acessível. |
| A3 | [pipeline.py](../plugins/narrated-demo/skills/narrated-demo/scripts/pipeline.py) confere extremos de vídeo, continuidade do áudio decodificado, limite de um quadro AAC mais arredondamento e cobertura da fala. | Duas cenas a 60 fps com duração fracionária passaram. A cópia com áudio encurtado para 1 s e vídeo mantido foi rejeitada pela duração do áudio. |
| A4 | Tutorial exige texto e fala úteis em before e after. | Cada campo ausente de conteúdo, inclusive espaços, é rejeitado. Demo aceita fases opcionais. |
| A5 | A suíte Windows distingue erro de importação, falha de execução e rejeição esperada. | Controle positivo, importação ausente e casos de raiz, propriedade e arquivo ZIP. RemoteSigned limitado ao processo de teste. |
| A6 | O autoteste confere a validação da descrição e o resultado vazio antes de digitar. O resultado usa uma região de status. | Chromium real com formulário válido, required removido, resultado prévio indevido e envio por teclado. |
| A7 | O autoteste reserva a pasta antes de gravar o plano. | Reutilização recusada sem alterar o plano existente e segunda pasta aceita. |
| A8 | [Comparador de fontes](../plugins/narrated-demo/skills/narrated-demo/scripts/audit_sources.py) distingue missing, different e equal. | Ausência dos dois lados, ausência unilateral em ambas as direções, igualdade e diferença. |
| A9 | Manifesto v2 referencia arquivos, estágios e hashes. Cache v1 substitui o formato sem versão. Exemplos delimitam o passo 0. | Alterações isoladas de cada arquivo, inclusive SRT, e do manifesto invalidaram a leitura. Cache antigo foi recusado. |
| A10 | A validação de plano rejeita dispositivo móvel. Leitura e junção recusam capturas de toque. | Testes de plano, importação, merge e captura desktop. |
| A11 | Trava exclusiva ao lado da pasta antes da preparação até o fim da manutenção. | Contenção durante instalação, rollback e arquivamento. Reparo em nova geração e retorno ao Python anterior confirmados no runtime de teste. |
| A12 | [Workflow](../.github/workflows/test.yml) verifica documentos e metadados em PR e push. Só mudanças em docs ou Markdown da raiz podem dispensar o job Windows. | Validação local de links, mapas, exemplos e manifestos com [check_docs.py](../tools/check_docs.py). Consulte a release para verificar o resultado remoto do commit publicado. |
| A13 | URL e lista de uploads verificadas antes de iniciar Chromium. | URL incompleta, lista vazia, caminho válido e controles de plano em Node. |

## Resultados locais

Guardian 2.4.4, etapas de desenvolvimento e verificação. A00 coordenou a integração. S05 cuidou de captura, S08 de manutenção, S18 dos contratos e S16 da CI. G01 revisou as mudanças separadamente. O parecer levou a acrescentar o caso de duas cenas, verificar a origem do ONNX Runtime e distinguir falha do seletor nativo. A descoberta de testes sem runtime agora identifica explicitamente a dependência de mídia.

| Suíte | Testes aprovados |
|---|---:|
| [Distribuição](../tests/test_distribution.py) | 11 |
| [Ativação e integridade](../tests/test_delivery.py) | 8 |
| [Contratos e agendamento](../plugins/narrated-demo/skills/narrated-demo/scripts/test_pipeline.py) | 13 |
| [Captura e teclado](../tests/test_capture.py) | 6 |
| [Mídia, marcador e truncamento](../tests/test_media.py) | 1 |
| **Total** | **39** |

O autoteste completo foi executado à parte com Python 3.12.10, Node 24.11.0, Playwright 1.63.0, ONNX Runtime 1.30.0 e FFmpeg/FFprobe 9.0.2. Os dois builds por voz preservaram hashes e horários dos estágios reutilizados. Os comandos validate, review e sample concluíram para ambas as vozes. Uma primeira repetição durante uma edição do pipeline invalidou o cache. A execução final usou código estável.

| Voz | Saída | LUFS | Pico dBTP | SHA-256 do MP4 |
|---|---|---:|---:|---|
| Dora | 1920×1080, 60 fps, 14,017 s | −16,84 | −1,49 | `76ef1fbab93deec5540954965a334533109e547545f6efb0339062d19a4b0068` |
| Alex | 1920×1080, 60 fps, 14,083 s | −16,95 | −1,47 | `b391f0a42f37c7e891a532fd9076ac6b41a69ce2cbb01f77ae54f68f9185c560` |

A inspeção amostral mostrou o formulário, o cursor, a descrição e o resultado fictício. As faixas de áudio extraídas foram ouvidas até os encerramentos “Obrigada” e “Obrigado”. Não houve revisão visual quadro a quadro ou nova aprovação humana. Os estados de revisão humana nos arquivos de QA continuam sem verificação.

### Como repetir

Na raiz do checkout com o runtime instalado, defina `$arquivo` como caminho absoluto do runtime.json. Os dois últimos testes precisam do caminho para usar os binários reais.

```powershell
$runtime = Get-Content -LiteralPath $arquivo -Raw | ConvertFrom-Json
foreach ($teste in 'tools/check_docs.py','tests/test_distribution.py','tests/test_delivery.py','plugins/narrated-demo/skills/narrated-demo/scripts/test_pipeline.py') {
    & $runtime.python $teste
    if ($LASTEXITCODE) { throw "Falha em $teste" }
}
foreach ($teste in 'tests/test_capture.py','tests/test_media.py') {
    & $runtime.python $teste $arquivo
    if ($LASTEXITCODE) { throw "Falha em $teste" }
}
```

Repita o [autoteste completo](OPERACAO.md) em seguida. O runtime usa o diretório do usuário por padrão. Neste ensaio, instalação, reparo e rollback ocorreram em pasta isolada. A desinstalação recuperável foi testada com uma pasta de teste identificada como própria.

### Limites operacionais

O primeiro diagnóstico encontrou uma interrupção nativa ao importar ONNX Runtime com a biblioteca de sistema 14.28. O teste local passou com a biblioteca Microsoft VCLibs Desktop 14.40 já instalada e assinada. O seletor não instala componentes do Windows. Uma máquina sem biblioteca compatível ainda pode exigir intervenção do administrador.

A interface do catálogo Codex, cargas longas, falha física de disco e aplicações de clientes permanecem **NOT VERIFIED**. Os dois mapas da distribuição 2.0.0 passaram pelo Archify e abriram localmente no Chromium, com 8 e 9 relações, sem erros de página. A conferência visual foi amostral. A seleção de arquivos da CI foi exercitada localmente com documentação, instalador, Install.cmd e marketplace. O conjunto de testes é local e não substitui a decisão de lançamento.
