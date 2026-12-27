# Guia da documentação e registro da auditoria

Nome atual **Narrated Demo Studio — AI Video Production, Voice & Virtual Presenters**. Os títulos e números das auditorias históricas permanecem vinculados às respectivas versões. A [arquitetura](ARQUITETURA.md) inclui agora mais quatro sequências sobre instalação e referências.

Em 27/12/2026, a revisão partiu de `3b9c63d` (38 arquivos Markdown). Naquela revisão, o Studio ainda era uma prévia. A distribuição pública reúne plugin e Studio 3.0.0 com movimento facial experimental **v7**. A árvore de desenvolvimento acompanha a [Fase A](MOVIMENTO-V8.md). Para saber o que funciona em cada instalação, comece pelo [README](../README.md) e confira o [histórico de mudanças](../CHANGELOG.md).

## Onde conferir cada decisão

| Quando consultar | Documentos e alcance |
|---|---|
| Preparar voz, foto e autorização | [Referências](REFERENCIAS.md), [resultados](STUDIO-RESULTADOS.md) e [14 mapas](ARQUITETURA.md) |
| Integrar ao Codex em vários projetos | [Instalação por usuário e reversão](DESKTOP.md), [skill global](../desktop/narrated-demo/SKILL.md) |
| Instalar e operar o plugin | [Operação](OPERACAO.md), [skill de instalação](../plugins/narrated-demo/skills/setup/SKILL.md) e [skill de produção](../plugins/narrated-demo/skills/narrated-demo/SKILL.md) |
| Preparar e revisar uma captura | [Contratos](../plugins/narrated-demo/skills/narrated-demo/references/contracts.md), [Gravação](../plugins/narrated-demo/skills/narrated-demo/references/recording.md), [Narração](../plugins/narrated-demo/skills/narrated-demo/references/narration.md), [Qualidade da voz](../plugins/narrated-demo/skills/narrated-demo/references/voice-quality.md), [Validação](../plugins/narrated-demo/skills/narrated-demo/references/validation.md), [Diagnóstico](../plugins/narrated-demo/skills/narrated-demo/references/troubleshooting.md), [Licenças](../plugins/narrated-demo/skills/narrated-demo/references/licenses.md) |
| Entregar ou relatar problemas | [Segurança](../SECURITY.md), [terceiros](../THIRD_PARTY.md), [validação por versão](VALIDATION.md) e [publicação](RELEASE.md) |
| Entender o fluxo atual | [Mapas Archify e regeneração](ARQUITETURA.md), [arquitetura do Studio](architecture/STUDIO.md) e [requisitos](architecture/REQUIREMENTS.md) |
| Produzir o primeiro vídeo e habilitar recursos opcionais | [Studio](STUDIO.md), [retrato e voz por referência](PRESENTER.md), [motor neural](NEURAL.md) e [realismo facial](REALISMO.md) |
| Interpretar resultados | [Ensaios do Studio](STUDIO-RESULTADOS.md), [janelas longas](ENSAIOS-LONGOS.md), [v5](MOVIMENTO-V5.md), [v6](MOVIMENTO-V6.md), [v7](MOVIMENTO-V7.md) e [v8](MOVIMENTO-V8.md). Compare o mesmo perfil, duração e hardware |
| Consultar experimentos | [Audio2Face](A2F.md) e [laboratório de voz](../experiments/voice/README.md). Um ensaio local não comprova integração ao plugin |
| Reconstituir a pesquisa | [25 projetos](research/REPOSITORY-INVENTORY.md), [núcleo](research/CORE.md), [edição](research/EDITING.md), [avatar](research/AVATAR.md) e [voz](research/VOICE.md). As conclusões correspondem às revisões estudadas |
| Reconstituir a auditoria da versão 1 | [Auditoria](AUDITORIA.md), [cobertura](COBERTURA.md), [correções](CORRECOES.md) e [inventário original](inventario-v1.csv). Os totais históricos pertencem àquela árvore |

## Como atualizar

1. Compare as instruções com o código, os exemplos e os testes afetados. Separe recursos instalados, opcionais e experimentais. Preserve as condições e as limitações dos ensaios anteriores.
2. Se um fluxo mudar, atualize seu JSON e renderize o HTML conforme o [guia de arquitetura](ARQUITETURA.md). Abra o resultado offline, confira setas e mensagens e navegue com o teclado.
3. Na raiz do checkout Git, revise os arquivos novos antes de atualizar o [inventário atual](inventario.csv). A lista inclui arquivos rastreados presentes e novos arquivos não ignorados. Mantenha material privado fora da árvore. Execute cada comando e interrompa se houver erro.

~~~powershell
git status --short -uall
python -B tools/check_docs.py
python -B tools/check_research.py
python -B -m unittest discover -s tests -p 'test_documentation.py'
python -B tools/inventory.py --write
python -B tools/inventory.py
git diff --check
~~~

A [CI](../.github/workflows/test.yml) confere o inventário sem reescrevê-lo. Atualize-o também quando mudar código ou testes. O [gerador](../tools/inventory.py) calcula tamanho e SHA-256 após converter CRLF em LF nos arquivos sem byte nulo nos primeiros 8.000 bytes. O próprio CSV tem esses dois campos vazios para evitar autorreferência. O inventário descreve o checkout, sem atestar procedência de uma distribuição.

## Evidências e limites

A revisão incluiu os guias das skills, os registros históricos e as instruções de laboratório. Os oito mapas da primeira rodada passaram pela validação e renderização do Archify 3.4.0 e abriram em Chromium offline. O primeiro exemplo do Studio foi exercitado no Windows com Dora, dois slides e libx264, incluindo prévia, reaproveitamento da fala, entrega e verificação do recibo.

O [verificador](../tools/check_docs.py) cobre links locais em linha e âncoras simples, manifestos, exemplos do plugin, referências de versão e correspondência de participantes, mensagens e coordenadas verticais de origem das setas entre JSON e HTML. A revisão humana continua necessária para interpretar os fluxos, avaliar o vídeo e conferir condições de uso antes de redistribuir. A auditoria documental não reavaliou URLs e licenças externas em tempo real nem repetiu os ensaios longos de GPU.
