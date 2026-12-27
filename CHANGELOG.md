# Histórico

## 3.1.0-dev.1

Desenvolvimento local da Fase A. [Movimento v8](docs/MOVIMENTO-V8.md), análise de referências sintéticas, recuperação de memória CUDA, montagem de capítulos Kokoro, diagnóstico de importação e painel offline de avaliação. A versão publicada permanece em 3.0.0.

## 3.0.0

Nome completo do projeto na distribuição para Windows x64 **Narrated Demo Studio — AI Video Production, Voice & Virtual Presenters**. Os identificadores de instalação, a voz da Dora e a do Alex permanecem compatíveis. A clonagem e os avatares neurais continuam experimentais.

- [Referências](docs/REFERENCIAS.md) com recorte e medição do áudio, detecção facial, rascunho inativo e pré-verificação. QwenClone aceita até 24 cenas em lotes de oito e pode usar LAM com LivePortrait. O relevo suaviza transições e varia o piscar.
- [Skill global do Codex Desktop](docs/DESKTOP.md) com ativação por usuário, diagnóstico, atualização e restauração offline.
- [Projeto de cenas](docs/STUDIO.md) com slides, imagens, trechos de vídeo, narração e legendas. A validação precede a entrega em um diretório novo.
- [Retrato e voz por referência](docs/PRESENTER.md) com declaração local separada e verificações de integridade. [LivePortrait e alinhamento](docs/NEURAL.md) para Dora e Alex.
- [LAM e medição com MediaPipe](docs/REALISMO.md), [ensaios longos v4](docs/ENSAIOS-LONGOS.md), [calibração v5](docs/MOVIMENTO-V5.md), [ênfase da fala v6](docs/MOVIMENTO-V6.md) e [projeção v7](docs/MOVIMENTO-V7.md) com ensaios de 180 e 300 segundos.
- [Atlas de arquitetura](docs/ARQUITETURA.md) com doze sequências. A [auditoria documental](docs/DOCUMENTACAO.md) separa a referência vigente dos resultados históricos e descreve os controles da CI.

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
