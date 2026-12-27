# Primeiro tutorial e diagnóstico

[Início](../README.md) · [Fluxos](ARQUITETURA.md) · [Validação](VALIDATION.md)

## Qual instalação estou usando?

O **Narrated Demo Studio — AI Video Production, Voice & Virtual Presenters** 3.0.0 oferece dois fluxos locais no Windows. O pacote completo traz o plugin e a CLI do Studio. Para usar a CLI, abra o PowerShell na raiz do pacote extraído ou do checkout. A instalação isolada do plugin contém apenas o fluxo de captura e narração.

| Objetivo | Entrada | Conferência |
|---|---|---|
| Capturar um tutorial no navegador | Autoteste abaixo ou `self-test` no [Codex Desktop](DESKTOP.md) | Leia `active.json` em cada pasta de voz e confira a geração selecionada. |
| Produzir slides com Dora ou Alex | [CLI do Studio](STUDIO.md) ou comando `studio` do lançador | Confira `receipt.json` com `python -m studio --verify PASTA` usando o Python do runtime ou `verify PASTA` no lançador. |

O exemplo de slides usa Kokoro e `--encoder libx264` na CPU. A aceleração por GPU, a animação por foto e a clonagem de voz são experimentais e opcionais. Os pesos são obtidos separadamente. Consulte os [avisos de terceiros](../THIRD_PARTY.md) e os [cuidados com referências privadas](REFERENCIAS.md).

Se a skill já estiver instalada para sua conta, consulte os caminhos ativos antes de diagnosticar ou reparar. No PowerShell, com Python 3.12 ou superior, execute a partir de qualquer projeto.

```powershell
$nd = "$HOME/.agents/skills/narrated-demo/run.py"
python -I -B $nd info
if ($LASTEXITCODE) { throw 'Verifique a instalação por usuário' }
python -I -B $nd doctor
if ($LASTEXITCODE) { throw 'Confira o componente indicado no diagnóstico' }
```

Confira `mode` em `info`. No modo `core`, o diagnóstico verifica o runtime básico. No modo `extended`, verifica também os componentes experimentais, incluindo LAM, NVENC e MediaPipe. Registre separadamente a versão do código indicada em `info` e a geração do runtime selecionada em `runtime.json`.

O autoteste do plugin abaixo usa o runtime da instalação autônoma. Para usar o runtime global, substitua a variável `$arquivo` pelo caminho `runtime` indicado em `info` e `$app` pelo subdiretório `app` do caminho `plugin` da mesma saída.

## Como testar sem acessar um aplicativo real?

Use PowerShell na raiz do checkout em Windows x64 com a instalação já autorizada e concluída. Para outro destino, ajuste apenas a primeira linha. O exemplo cria uma saída exclusiva no diretório temporário. Antes de limpar arquivos temporários, guarde o que desejar conservar.

```powershell
$arquivo = "$env:LOCALAPPDATA/NarratedDemo/runtime/runtime.json"
$app = "./plugins/narrated-demo/app"
$runtime = Get-Content -LiteralPath $arquivo -Raw -Encoding UTF8 -ErrorAction Stop | ConvertFrom-Json
$saida = Join-Path $env:TEMP ("narrated-" + [guid]::NewGuid().ToString("N"))
& $runtime.python "$app/runtime.py" doctor --runtime $arquivo
if ($LASTEXITCODE) { throw 'Diagnóstico falhou' }
& $runtime.python "$app/self_test.py" $arquivo $saida
if ($LASTEXITCODE) { throw 'Autoteste falhou' }
$saida
```

O teste tenta salvar em branco, digita uma descrição e espera a confirmação na página fictícia local. A captura precisa ter três passos e estado `complete`. Em `recording/timeline.json`, confira se `steps[0].validation` contém `label` igual a `Descrição` e `resultEmpty` igual a `true`. Sem essa evidência, o autoteste interrompe antes da síntese. A mensagem final comprova o comportamento da página local, sem testar persistência em servidor.

Em cada pasta de voz, consulte `integration-tests.json` para verificar o reaproveitamento dos estágios no segundo build. Uma nova captura exige outra pasta.

## O que entregar?

1. Compare voz e legendas com as ações. Confira preparação, movimento e último estado de cada cena. No modo `tutorial` do autoteste, cada unidade exige texto e fala antes e depois da ação. No modo `demo`, a fala final é opcional.
2. Gere amostras e confira o hash do MP4 usando as variáveis da seção anterior.

```powershell
foreach ($voz in 'Dora','Alex') {
    & $runtime.python "$app/runtime.py" review --runtime $arquivo --config "$saida/config-$voz.json"
    if ($LASTEXITCODE) { throw "Falha na revisão de $voz" }
    $ativo = Get-Content -LiteralPath "$saida/$voz/active.json" -Raw -Encoding UTF8 -ErrorAction Stop | ConvertFrom-Json
    $pasta = "$saida/$voz/generations/$($ativo.generation)"
    $qa = Get-Content -LiteralPath "$pasta/qa.json" -Raw -Encoding UTF8 -ErrorAction Stop | ConvertFrom-Json
    $manifesto = Get-Content -LiteralPath "$pasta/manifest.json" -Raw -Encoding UTF8 -ErrorAction Stop | ConvertFrom-Json
    $amostras = Get-Content -LiteralPath "$saida/$voz/review/$($ativo.generation)/samples.json" -Raw -Encoding UTF8 -ErrorAction Stop | ConvertFrom-Json
    $hash = (Get-FileHash -LiteralPath "$pasta/final.mp4" -Algorithm SHA256 -ErrorAction Stop).Hash
    if ($hash -ne $qa.sha256 -or $hash -ne $manifesto.output_sha256 -or $hash -ne $amostras.video_sha256) { throw "Revisões divergentes para $voz" }
    $qa.technical.status
    "$pasta/final.mp4"
}
```

3. Abra as amostras de `review/<id da geração>` na pasta de cada voz e ouça o vídeo completo. O hash acima cobre somente o MP4. Confira também `captions.srt`, `captions.vtt`, a timeline de saída e os tempos finais. Registre o que foi visto e ouvido, o hash e as pendências.
4. Preserve o conjunto revisado. Para compartilhar, separe mídia e legendas dos arquivos internos com caminhos, dados de tela e roteiro. A publicação depende de decisão própria do responsável.

### E se eu já tiver vídeos de versões anteriores?

O plugin 2.0.0 já organizava as entregas por geração. Preserve o conjunto completo e a configuração original. Confira a entrega com o ambiente que a produziu antes de comparar com uma nova geração. A versão 2 do manifesto continua identificando o formato desse arquivo.

Para uma saída da versão 1.0.0 sem `active.json`, preserve os arquivos antigos e execute `build` com os originais em uma saída dedicada. O cache sem versão é recalculado. A validação técnica em separado não altera o QA arquivado.

Se houver falha, leia a geração que active.json identifica. Não publique arquivos de work nem uma geração não referenciada. Depois de verificar e arquivar uma entrega, defina com o responsável quais versões e capturas reter. O plugin não apaga automaticamente gerações. A trava build.lock é liberada ao fechar o processo, embora o arquivo permaneça.

## Como usar outra aplicação?

Confirme permissão, ambiente e dados. Use o plano criado pelo autoteste como referência de formato. Substitua URL, ações e expectativas. A partir da raiz do plugin, execute cada linha apenas após conferir a saída anterior. Os nomes em maiúsculas representam caminhos a substituir. Use o Python indicado em runtime.json.

```text
python app/runtime.py capture --runtime RUNTIME --plan PLANO --output CAPTURA_NOVA
python app/configure.py --runtime RUNTIME --recording CAPTURA_NOVA/timeline.json --units UNIDADES --output SAIDA_NOVA --config CONFIG_NOVA --voice Dora
python app/runtime.py build --runtime RUNTIME --config CONFIG_NOVA
python app/runtime.py validate --runtime RUNTIME --config CONFIG_NOVA
python app/runtime.py review --runtime RUNTIME --config CONFIG_NOVA
```

Escreva [unidades](../plugins/narrated-demo/skills/narrated-demo/references/contracts.md) depois de conferir a captura. Ajuste project, module, coverage e léxico antes do build. Guarde a configuração fora da árvore do plugin. Se mudar a voz, reveja também a apresentação e a concordância do encerramento.

## O que fazer quando falhar?

| Sintoma | Primeira verificação | Decisão |
|---|---|---|
| PowerShell não carrega Common.ps1 | Consulte Get-ExecutionPolicy -List no shell afetado e procure PSSecurityException. | Siga a política do ambiente. Um erro de carregamento invalida testes de rejeição. |
| Doctor falha | Confira o destino e o primeiro componente ausente. | Preserve a instalação atual. Repare somente com autorização. |
| EEXIST em frames | Examine o destino da captura. | Escolha diretório novo. Mantenha a captura anterior. |
| Fala ou cena incompleta | Compare source_span, lead, visual_duration e duration em timeline.json. | Verifique trilhas e diagnóstico em [correções](CORRECOES.md). |
| Falha após mudança do texto | Verifique active.json e use a configuração da última entrega. | Isole a tentativa. Não combine o MP4 anterior com legendas recém-geradas. |
