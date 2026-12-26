# Histórico

## 2.0.0

- [Treze correções](docs/CORRECOES.md) com testes de regressão para captura, tempo, voz, entrega e manutenção.
- A entrega ativa agora fica em `generations/<id>`, apontada por `active.json`. Guarde os arquivos anteriores e execute um novo build para obter um manifesto v2.
- A captura aceita somente desktop. A validação rejeita fases obrigatórias sem texto ou fala, trilhas incompletas e alterações de legendas.
- A integração contínua verifica documentação em PRs e pushes. [Mapas de arquitetura](docs/ARQUITETURA.md) e [operação](docs/OPERACAO.md) atualizados.

## 1.0.0

- Concordância do encerramento: Dora diz “Obrigada”; Alex mantém “Obrigado”, com teste de regressão.
- Utilitário para regenerar o exemplo fictício corrigido em uma saída separada, preservando o original revisado.
- Aprovação humana dos exemplos Dora/Alex e promoção da distribuição Windows x64.

## 1.0.0-rc.1

- Plugin autocontido com setup e diagnóstico, sem clone adicional.
- Locks Python com hashes e npm com integrity.
- FFmpeg/FFprobe 9.0.2 fixados por checksum, substituindo builds antigos.
- Instalações por geração, arquivo anterior preservado, rollback e desinstalação recuperável.
- Proteção de raízes, ZIPs, caminhos longos e suporte a apóstrofos no caminho de concatenação.
- Testes de distribuição e pipeline e gate explícito de aprovação de áudio.

## 0.1.0-beta.1

- Primeira publicação Windows, síntese local Dora/Alex, captura Cutaway e testes fictícios 1080p60.
