# Evidências por versão

## Narrated Demo Studio 3.1.0

Confira os [ensaios da Fase A](MOVIMENTO-V8.md) e o [procedimento de liberação](RELEASE.md). Verifique o SHA da tag e as execuções do GitHub Actions antes de comparar os hashes dos três artefatos publicados. Na instalação atualizada, confira version e mode pelo comando info e execute doctor.

A montagem de uma hora foi exercitada com capítulos de slides repetidos. O limite por projeto neural continua em cinco minutos. As verificações sintéticas não certificam fidelidade de uma pessoa real.

## Narrated Demo Studio 3.0.0

Registre o commit, a versão do runtime e o hash de cada mídia. O [guia de liberação](RELEASE.md) descreve os critérios para o pacote. Os procedimentos a seguir permitem conferir uma instalação específica.

| Fluxo distribuído | Evidência a conferir |
|---|---|
| [Captura com o plugin](OPERACAO.md) | Autoteste com Dora e Alex, `integration-tests.json` por voz, geração indicada em `active.json`, manifesto e QA do MP4. |
| [Slides com a CLI](STUDIO.md) | Projeto de slides, voz Kokoro, codificação `libx264` e resultado de `--verify` para a pasta de saída. Confira o campo `preview` do recibo para distinguir uma amostra da entrega final. |

### Recursos experimentais

A animação por foto, a clonagem de voz e a aceleração por GPU exigem verificações independentes. Os testes de captura e de slides em CPU não exercitam esses recursos.

Consulte os [resultados do Studio](STUDIO-RESULTADOS.md), a [referência v6](MOVIMENTO-V6.md) e os [ensaios de movimento v7](MOVIMENTO-V7.md). Os resultados valem para as configurações e mídias descritas em cada ensaio.

Na raiz do checkout, execute `python -B -m unittest discover -s tests -p "test_*3.py" -v` com as dependências do [Studio](STUDIO.md). Para os casos que exigem mídia real, aponte `NARRATED_DEMO_RUNTIME` para o caminho absoluto de `runtime.json`. Registre separadamente falhas e casos ignorados. A descoberta de testes por si só não reproduz os ensaios longos em GPU nem a avaliação humana.

Para as [referências privadas](REFERENCIAS.md), a suíte inclui a preparação de foto e voz, a rejeição de declarações inativas e a revogação antes do segundo lote. Consulte os [casos de entrada](../tests/test_intake3.py) para distinguir as verificações locais das chamadas simuladas.

### Instalação por usuário

Execute `python -B -m unittest discover -s tests -p "test_desktop.py" -v` separadamente. Os [testes do lançador](../tests/test_desktop.py) isolam a instalação em pastas temporárias e simulam o diagnóstico na troca de versão. Para registrar evidência do ambiente real, siga o [guia do Desktop](DESKTOP.md), identifique a versão instalada e anote separadamente os resultados de `doctor`, `self-test` e da verificação de cada produção. O autoteste de Dora e Alex cobre o tutorial fictício. Para avaliar uma voz clonada ou um retrato animado, registre a revisão da mídia específica autorizada.

## Versão 2.0.0

Consulte os [resultados locais por correção](CORRECOES.md). A [release](https://github.com/DanielCosta3415/narrated-demo/releases/tag/v2.0.0) identifica o commit, a execução do Windows e os hashes do pacote. Os hashes abaixo pertencem à versão histórica e não aprovam outra geração.

## Versão 1.0.0

A tag v1.0.0 aponta para `224dfc6d3d0387213ebd8b486c728681b5411dbe`. A consulta por SHA e evento push retornou sucesso para Windows validation nas execuções [37733018232](https://github.com/DanielCosta3415/narrated-demo/actions/runs/37733018232) e [37733355961](https://github.com/DanielCosta3415/narrated-demo/actions/runs/37733355961). O resultado é do código publicado. A [auditoria local](AUDITORIA.md) registra o que foi repetido e os limites do ambiente.

O exemplo corrigido de Dora é o de hash iniciado por `e6cc0ca0`. O exemplo aprovado de Alex começa por `b484c24a`. O relato histórico abaixo preserva os hashes completos e a versão substituída. Não houve nova audição nesta auditoria.

## Candidata 1.0.0-rc.1

Verificado localmente em 08/10/2026:

- 8 testes de distribuição e 9 de pipeline aprovados; as duas skills passaram no validador formal.
- Instalador com locks, checksums, marcador de propriedade, proteção de ZIP e configuração por geração executado em diretório isolado. Falha de MAX_PATH do Expand-Archive encontrada e corrigida com extração por caminhos estendidos.
- Teste completo de captura, Dora/Alex, renderização, retomada e decodificação aprovado com FFmpeg/FFprobe 9.0.2, inclusive saída com espaços, acentos e apóstrofo.
- Diagnóstico executado da cópia realmente instalada do plugin `1.0.0-rc.1` no cache do Codex; todos os recursos necessários estavam presentes, sem checkout adicional.
- Quatro quadros amostrados (preparação e resultado de cada voz) inspecionados: cursor e formulário legíveis, legendas iniciais legíveis e resultado fictício visível.
- Dora: SHA256 `d2d71be7e58a92128d0d6890bf5067826a64c52728b2b6b92f8bbfe797416b3e`, −16,85 LUFS / −1,46 dBTP.
- Alex: SHA256 `b484c24a5746faf979b2d139e60bc5a98a0461988c9c2a4f9d78235739f5878e`, −16,96 LUFS / −1,46 dBTP.

A beta anterior passou no runner independente: https://github.com/DanielCosta3415/narrated-demo/actions/runs/37729616933 . Esse resultado não aprova automaticamente o novo commit candidato. Consulte a execução do workflow no commit da candidata; ele também testa reparo em outra geração e rollback real.

O commit da candidata passou no runner independente: https://github.com/DanielCosta3415/narrated-demo/actions/runs/37731418203 . Isso não aprova automaticamente alterações posteriores.

Em 08/10/2026 foi registrado o retorno humano: ambos os exemplos acima estão claros e sem cortes, com uma ressalva no encerramento da Dora (“Obrigado” deveria ser “Obrigada”). O exemplo do Alex foi preservado com o mesmo hash. A Dora foi regenerada com narração e legendas corrigidas, SHA256 `e6cc0ca04c0ac9bd3523fa7b9e52d833a83bf1d9855910d9654f327fc077cec9`: decodificação completa, 1920×1080, 60 FPS e retomada passaram; loudness decodificado −16,85 LUFS / −1,41 dBTP. Um quadro do encerramento foi inspecionado e mostra “Obrigada”, cursor e resultado legíveis. Nove testes de distribuição passaram, incluindo concordância por narrador.

O usuário confirmou posteriormente o encerramento corrigido da Dora (“Agora sim”), aprovando o arquivo regenerado identificado acima. Alex permanece aprovado com seu hash original. O commit de correção passou no runner independente: https://github.com/DanielCosta3415/narrated-demo/actions/runs/37732485192 . A publicação estável exige também sucesso do workflow no commit que define a versão 1.0.0; o resultado deve ser consultado nesse commit. As aprovações humanas estão registradas aqui, separadas da QA automática. A inspeção visual de quadros foi amostral, não integral; não há alegação de revisão contínua pelo agente.

Os limites de plataforma, assinatura e cadeia de download estão em [RELEASE.md](RELEASE.md) e [SECURITY.md](../SECURITY.md). A seção histórica abaixo descreve apenas a beta e seus componentes antigos.

## Beta anterior · verificações de 08/10/2026

- Instalação em diretório isolado no Windows x64 existente, sem depender do Python/Node global para o pipeline.
- Python 3.12.10 gerenciado por uv 0.8.22; Node 24.11.0; Playwright 1.63.0, Chromium 153.0.8010.12.
- Checksums dos arquivos uv, Node, modelo ONNX e vetores de voz conferidos pelo instalador.
- Codex CLI 0.162.0-alpha.2 registrou o marketplace local e listou o plugin como instalado e habilitado.
- Oito testes unitários passaram. A execução inicial no sandbox falhou na limpeza do diretório temporário; a repetição autorizada passou.
- Teste fictício com captura real, síntese Dora e Alex e renderização: ambos passaram em decodificação completa, 1920×1080, 60 FPS, cadência, sincronização temporal, áudio e legendas.
- Reexecução preservou hashes e timestamps dos estágios reutilizáveis. Modelo ausente e temporização inválida foram rejeitados.
- Loudness decodificado: Dora −16,85 LUFS / −1,42 dBTP; Alex −16,93 LUFS / −1,49 dBTP.
- Quadro de resultado da Dora inspecionado: formulário legível, dado fictício, resultado e cursor visível.

## Beta anterior · limitações à época

- Não foi realizada audição contínua nem revisão visual integral dos dois vídeos; a QA mantém essas categorias como não verificadas.
- Teste local isolado não equivale a instalação em máquina independente. Workflow Windows foi preparado, mas seu resultado remoto deve ser consultado antes de alegar sucesso.
- Não foi verificada descoberta visual na interface do aplicativo Codex; o teste da integração foi pelo CLI.
- Não há certificação para macOS, Linux, Windows ARM ou outros agentes.
- Beta sem atualizador/desinstalador automático, assinatura de executável ou listagem no diretório público de plugins.
- Dependências Python estão fixadas por versão; a cadeia transitiva npm e o download gerenciado do Python não possuem lock de hashes completo nesta beta.
- As licenças de terceiros foram preservadas/documentadas; isso não constitui parecer jurídico sobre vozes/dados de treinamento.

Nenhum áudio, dado de cliente, vídeo do projeto de origem, runtime ou credencial é incluído no Git. Os testes usam somente a fixture fictícia.
