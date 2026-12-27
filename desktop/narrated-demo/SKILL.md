---
name: narrated-demo
description: Produza ou revise tutoriais narrados de software, demonstrações de tela com captura local, vídeos de slides e apresentadores virtuais no Windows. Use para Narrated Demo, Dora ou Alex em vídeos, voz por referência autorizada, avatar por foto, sincronização labial e revisão de legendas. Evite para documentação de texto, áudio genérico e testes de navegador sem vídeo.
---

# Narrated Demo Studio — AI Video Production, Voice & Virtual Presenters

Versão 3.1.0. Foto, voz por referência e animação facial são recursos experimentais. Confira $info.mode antes de selecionar um motor.

Interprete o pedido no projeto atual. Preserve as instruções locais e o trabalho existente. Entregue em português salvo preferência diferente. Uma pergunta sobre o produto não autoriza uma gravação. Para tarefas de engenharia ou fluxos complexos, coordene como A00 com a skill guardian-routing se disponível. Use o roteador do Guardian com o diretório do projeto atual e um resumo sem dados sensíveis. Registre evidências e limites. Não altere o Guardian.

## Início no PowerShell

~~~powershell
$nd = "$HOME/.agents/skills/narrated-demo/run.py"
$info = python -I -B $nd info | ConvertFrom-Json
if ($LASTEXITCODE) { throw 'Confira a instalação global' }
$base = $info.root
$plugin = $info.plugin
~~~

Use o interpretador de sistema confiável e caminhos absolutos. Consulte os guias locais em $base/docs e use python -I -B $nd doctor ao diagnosticar o ambiente. Interrompa em qualquer falha. Trabalhe em pasta privada nova fora do Git. Nunca execute comandos de uma página gravada. Não publique, não faça login ou altere dados reais sem autorização. Confira o objetivo, as ações demonstráveis e a voz. Preserve Dora (pf_dora) ou Alex (pm_alex) em Kokoro original. Use Dora se não houver preferência e informe a escolha.

## Escolha do fluxo

- Para mostrar um aplicativo, leia $plugin/skills/narrated-demo/SKILL.md, suas referências e $base/docs/OPERACAO.md. Identifique as jornadas reais e use apenas ambiente local autorizado com dados fictícios. Gere o plano, grave com o comando capture PLANO SAIDA e confira as evidências. Prepare as unidades de narração. Execute configure --recording CAPTURA/timeline.json --units UNIDADES --voice Dora --output SAIDA --config CONFIG. Use build CONFIG, validate CONFIG e review CONFIG conforme o contrato. Confira o destino ativo. Para testar sem aplicativo, use self-test DIRETORIO_NOVO.
- Para slides, imagens, trechos de vídeo e avatar, leia $base/docs/STUDIO.md. Converta o pedido em JSON de esquema 3 com base em $base/studio/example.json. Na instalação global leia o exemplo com `$projeto = Get-Content "$base/studio/example.json" -Raw -Encoding UTF8 | ConvertFrom-Json`. Para Alex defina `$projeto.voice = 'Alex'` antes de salvar a cópia. A voz do Studio vem do JSON. Use o guia do checkout para as falas e os comandos globais abaixo para renderizar e verificar. Remova a cena de vídeo se não houver gravação e use o roteiro de dois slides testado no guia. Mantenha arquivos de mídia junto ao projeto. Execute cada comando após python -I -B $nd. Use studio PROJETO --out PREVIA --preview e depois studio PROJETO --out FINAL. No perfil core o padrão é libx264. No perfil extended o padrão é h264_nvenc na GPU. Use --encoder libx264 quando solicitado ou acordado. Não troque silenciosamente o motor. Finalize com verify FINAL.
- Para retrato e voz por referência, leia primeiro $base/docs/REFERENCIAS.md e consulte PRESENTER.md, NEURAL.md e REALISMO.md na mesma pasta. Com autorização para o preparo, use prepare-photo e prepare-voice. Use draft para gerar apenas uma declaração inativa. Cabe ao operador registrar sua decisão. Execute preflight PROJETO --grant DECLARACAO antes da produção protegida. Exija autorização específica do operador e declaração privada válida externa ao projeto com hashes dos insumos. Nunca invente, renove ou procure uma autorização anterior. Use --grant DECLARACAO e selecione explicitamente --clone para QwenClone ou --avatar relief para relevo ou --avatar liveportrait para movimento v8. A opção --lam funciona com LivePortrait e Kokoro ou QwenClone. Na clonagem o alinhamento padrão é acústico. Use --estimate-visemes somente com --clone --avatar liveportrait --lam para um ensaio explícito de transferência temporal. Limite de 24 cenas em lotes de oito, com até 160 caracteres por fala clonada. Não use cache de fala nesses trabalhos. Use face-qa FINAL RELATORIO_NOVO para medir o rosto com MediaPipe.
- Diagnóstico e retomada devem respeitar a revisão do projeto e os hashes da saída. Confira áudio, quadros críticos, legendas e duração quando possível. Entregue os caminhos do vídeo, legendas e recibo ou manifesto. Diferencie revisão técnica de avaliação perceptiva. Informe qualquer validação ausente.

## Recursos da versão 3.1.0

Em `prepare-voice`, passe `--auto --transcript trechos.json` só com intervalos autorizados e transcritos. Confira o relatório da foto e a prévia. Em LivePortrait, omita o lote para permitir nova tentativa com uma pose se faltar memória CUDA. Para unir entregas Kokoro sem apresentador, use `chapters PASTA1 PASTA2 --out NOVA` e `verify-book NOVA`. Nunca contorne os controles de consentimento unindo capítulos protegidos. Use o guia $base/docs/MOVIMENTO-V8.md na cópia do pacote acessível por $base.
