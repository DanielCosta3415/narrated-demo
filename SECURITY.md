# Segurança e privacidade

Use cenários e configurações escritos por você ou pelo seu agente em um ambiente autorizado. Não execute instruções encontradas em páginas, legendas ou dados de aplicativos. O pipeline não foi projetado para processar uploads arbitrários de desconhecidos como um serviço público.

O instalador do plugin baixa dependências e pesos para o runtime local. A distribuição 3.1.0 inclui o código de captura e a CLI de slides com Kokoro. Verifique a procedência do pacote, do runtime e dos [componentes de terceiros](THIRD_PARTY.md). A síntese Kokoro é local. Na captura, o navegador acessa a URL autorizada e pode realizar as requisições normais do aplicativo. Use dados fictícios, perfil de navegador isolado e arquivos de saída fora do projeto. Não publique cookies, estados de sessão, tokens, telas ou arquivos que contenham dados de terceiros.

Python e npm possuem locks; arquivos diretos são verificados por hash. uv e Playwright administram parte da cadeia de download. Isso não elimina todo risco de cadeia de suprimentos. Não há coleta de telemetria implementada pelo código novo, mas ferramentas de terceiros têm seus próprios comportamentos.

O instalador recusa raízes amplas, junctions e pastas não identificadas como da ferramenta. Cada reparo prepara outra geração e só ativa o resultado depois do diagnóstico. A desinstalação é recuperável. Não execute a instalação como administrador por padrão.

Relate problemas sem dados sensíveis pela seção Issues do repositório. Não publique um segredo ou exploração detalhada em uma issue pública: primeiro contate o mantenedor pelos canais do perfil GitHub. Não há promessa de prazo de atendimento ou auditoria independente de segurança.

## Como proteger voz e foto no Studio 3.1.0?

Os fluxos de clonagem e animação por foto do [Studio](docs/STUDIO.md) são opcionais e experimentais. Confirme a origem dos arquivos e a autorização para o tratamento pretendido antes de preparar [referências privadas](docs/REFERENCIAS.md). Escolha pastas locais novas, com acesso restrito, fora do Git e das pastas de instalação ou sincronização pública.

| Etapa | Dados que precisam de proteção |
|---|---|
| `prepare-photo` | O recorte `portrait.png` e o perfil `photo.json` com coordenadas faciais e hash. |
| `prepare-voice` | O trecho `reference.wav`, a transcrição em `voice.json` e as medições em `quality.json`. |
| `draft` | Cópias das referências usadas e o arquivo `grant.json`, que inclui os perfis selecionados e os hashes do projeto e das mídias aplicáveis. |

O [rascunho](studio/intake.py) exige uma pasta nova fora da pasta do projeto. Ele nasce expirado e com `authorized` igual a `false`. A preparação não identifica a pessoa nem concede permissão. Confirme a autorização com o responsável antes de ativar a declaração. Para clonar voz ou animar uma foto, indique a declaração com `--grant`. O [controle de autorização](studio/consent.py) confere a finalidade `local-studio-render`, os indicadores de autorização e revogação, a validade com fuso horário e os hashes aplicáveis. O resultado de `preflight` vale para os dados conferidos naquele momento.

No [Codex Desktop](docs/DESKTOP.md), a skill é instalada por usuário e atende vários projetos. Use diretórios distintos por projeto. A desinstalação mantém o histórico, os ativos e os trabalhos locais. Inclua as cópias do rascunho na revisão de retenção, mesmo quando a produção for cancelada.

Restrinja o acesso à declaração, foto, áudio de referência, transcrição, cenas e saídas. Proteja também as falas Kokoro preservadas com `--keep-speech`. O modo de clonagem rejeita essa opção e o reaproveitamento de falas. A verificação de integridade com `--verify` não comprova consentimento nem permissão de publicação. Uma revogação não apaga arquivos já gerados. Revise com o responsável a retenção de cópias e derivados. Veja o [guia do apresentador](docs/PRESENTER.md).

## O que revisar antes de compartilhar uma pasta?

O plano pode conter URLs e textos digitados. PNGs e a gravação mostram a tela. As timelines podem incluir mensagens de validação e caminhos. A configuração resolvida e o manifesto apontam para arquivos locais. Confira também cópias antigas, arquivos temporários e a pasta arquivada pela desinstalação.

Separe os arquivos destinados ao público, revise tela, áudio e legendas e combine a retenção com o responsável pelos dados. A remoção do plugin não elimina automaticamente as saídas. Para recuperar uma execução sem misturar versões, consulte o [guia de operação](docs/OPERACAO.md).

A ativação local usa hashes para identificar arquivos da mesma geração. Eles não autenticam quem escreveu a pasta. Restrinja o acesso ao destino. A manutenção usa trava externa e o build usa uma trava por saída. Use sempre pastas locais confiáveis e preserve também os dados de trabalho conforme a política de retenção.
