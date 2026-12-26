# Como o Narrated Demo produz um tutorial?

[Início](../README.md) · [Operação](OPERACAO.md) · [Achados e testes](AUDITORIA.md)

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

Edite as fontes de [instalação](atlas/instalacao.json) e [produção](atlas/producao.json) junto com as etapas acima. Os mapas descrevem o fluxo selecionado manualmente. O Archify valida e desenha a sequência. Para repetir com o binário da [revisão utilizada](../THIRD_PARTY.md), a partir da raiz, defina `$archify` como caminho de `archify/bin/archify.mjs`.

```powershell
foreach ($nome in 'instalacao','producao') {
    node $archify validate sequence "docs/atlas/$nome.json"
    if ($LASTEXITCODE) { throw 'Mapa inválido' }
    node $archify render sequence "docs/atlas/$nome.json" "docs/atlas/$nome.html"
    if ($LASTEXITCODE) { throw 'Falha ao gerar HTML' }
}
```

Abra os HTMLs localmente, compare o sentido das setas com os scripts e confira atribuições antes de distribuir. Não é preciso instalar Archify para executar o plugin.
