# Narrated Demo Studio no Codex Desktop

> Na versão 3.1.0, consulte o [guia da Fase A](MOVIMENTO-V8.md) para usar o movimento v8, o painel P01 e a montagem de capítulos.

**Narrated Demo Studio — AI Video Production, Voice & Virtual Presenters** · [Mapa do instalador](atlas/desktop.html) · [Preparação de voz e foto](REFERENCIAS.md). Para ter acesso a `prepare-photo`, `prepare-voice`, `draft` e `preflight` com uma instalação anterior, atualize a skill a partir do checkout revisado.

A integração por usuário expõe a skill `$narrated-demo` em projetos diferentes no Windows. Confira o campo version de info antes de usar recursos da Fase A. O Codex interpreta o pedido e prepara o projeto. O lançador executa as operações locais. A seleção implícita depende do contexto da conversa. A invocação explícita elimina a ambiguidade.

Em uma conversa nova, experimente “Use $narrated-demo para criar um tutorial deste sistema com a Dora. Use dados fictícios e entregue uma prévia”. O fluxo de engenharia usa o Guardian instalado quando aplicável. Não há serviço permanente, publicação ou download automático.

## Instalar o perfil básico no Windows x64

Extraia o ZIP conferido e execute Install.cmd no destino padrão para preparar o runtime. Na raiz extraída, com Python 3.12 ou superior, execute `python -I -B desktop/install.py install` para registrar a skill ou use `update` para uma instalação existente. Abra uma nova conversa. O modo `core` permite captura e montagem com Kokoro. Para avatar e clonagem use o ambiente completo descrito abaixo. A cada execução, assets/runtime.json seleciona automaticamente o modo extended. Sem esse arquivo, a skill procura o runtime padrão. Restaurar o código preserva essa seleção. Se o ambiente completo falhar, recupere os ativos de um backup conferido e rode doctor.

## Conferir a instalação

~~~powershell
$nd = "$HOME/.agents/skills/narrated-demo/run.py"
python -I -B $nd info
python -I -B $nd doctor
python -I -B $nd studio --help
~~~

Use um Python de sistema confiável, versão 3.12 ou superior. O render usa o Python 3.12.10 privado. Para testar captura e ambas as vozes, use `python -I -B $nd self-test PASTA_NOVA`. Para slides siga o [guia do Studio](STUDIO.md), substituindo a chamada de render por `python -I -B $nd studio PROJETO --out PASTA_NOVA --preview`. Confira a entrega com `python -I -B $nd verify PASTA_NOVA`. O perfil core usa libx264 e o extended usa h264_nvenc por padrão. A opção explícita de CPU é `--encoder libx264`.

Leia a [skill](../desktop/narrated-demo/SKILL.md) para os modos de captura, configuração, produção e verificação. Consulte [autorizações](PRESENTER.md), [LivePortrait](NEURAL.md) e [LAM e MediaPipe](REALISMO.md). As entradas protegidas exigem autorização separada por projeto. Não reutilize declarações de ensaio. O modo local não isola processos por conta. Revise planos e configurações antes de executá-los, inclusive caminhos internos de saída. Use pastas privadas separadas.

## Instalar em ambiente já preparado

Na raiz de um checkout confiável e revisado, confira `python -B tools/inventory.py`. O [importador de dependências](../desktop/assets.py) pressupõe o layout dos laboratórios locais deste projeto no diretório indicado. Requer rt com runtime.json e as árvores voice-lab3, portrait-runtime5, avatar-lab4, lam7 e mp7. Confira procedência, licenças e espaço antes de copiar. O importador não baixa dependências nem atribui direitos de redistribuição. Não use modelos ou pacotes de origem desconhecida.

~~~powershell
python -I -B desktop/assets.py ..
if ($LASTEXITCODE) { throw 'Confira os laboratórios e o destino' }
python -I -B desktop/install.py install
~~~

Os ativos ficam em `~/AppData/Local/NarratedDemo/desktop/assets`. Importe uma vez. Se o core já estiver instalado, troque o último comando acima por `python -I -B desktop/install.py update`. Mesmo sem mudança de código, update executa o diagnóstico. O [instalador](../desktop/install.py) identifica o pacote de código pelo SHA-256 do manifesto, executa o diagnóstico antes da troca e mantém versões em `desktop/versions` sob a mesma base. A cópia empacotada inclui fontes e testes citados nos guias para leitura offline. Execute os instaladores e os testes de manutenção no checkout revisado. O diagnóstico confere a importação de Pillow e MediaPipe e o SHA-256 de Face Landmarker antes da ativação. O hash detecta divergências locais e não comprova autoria. A ativação não modifica as demais skills, a configuração do Codex ou o Guardian. Verifique em uma conversa nova se a skill aparece.

## Atualizar ou remover

Execute na raiz da revisão confiável desejada, com a mesma conta. Confira o inventário antes de atualizar. Cada linha abaixo é uma operação independente.

| Operação | Comando |
|---|---|
| Listar versão e histórico | `python -I -B desktop/install.py list` |
| Atualizar código e skill | `python -I -B desktop/install.py update` |
| Retirar a skill do catálogo | `python -I -B desktop/install.py uninstall` |
| Restaurar usando o ID informado | `python -I -B desktop/install.py restore ID` |

A desinstalação é reversível. Guarda a skill em `~/.agents/narrated-demo-history` e mantém versões, dependências e trabalhos do usuário. A restauração verifica a cópia arquivada e depende dos mesmos ativos compartilhados. Uma pasta de importação incompleta não deve ser ativada. Não apague um ambiente anterior antes de conferir a nova instalação. Se a pré-verificação falhar, mantenha a versão ativa e examine a mensagem de diagnóstico.
