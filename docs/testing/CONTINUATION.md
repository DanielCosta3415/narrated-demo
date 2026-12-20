# Studio 2.0 · ensaio com voz por referência e apresentação ilustrada

20/12/2026 · Base 69a411887e298be946f2e23f7f19623cf110342a na branch codex/studio-v2. Checkpoint 3 guardava 15 evidências, retomada sem divergências. O SHA-256 do anexo continuou igual ao registrado nos [requisitos](../requirements/STUDIO.md). A00 repetiu o --check do Studio-Dora com o manifesto 62b52daa… antes da nova implementação. A v1.0.0 permanece em 224dfc6. Sem instalação do plugin ou publicação.

## Escopo e decisões

A00 elevou a classificação baixa sugerida pelo roteador para alta pelo potencial de uso de identidades. S09 entregou o cache, S08 o apresentador, S26 avaliou a opção de voz, A00 integrou os componentes e executou as verificações. Aceite dos módulos limitado aos contratos abaixo, após [revisão independente G01](G01-CONTINUATION.md). G02 ainda não se aplica.

1. **M4.** Cache explícito por cena visual em diretório privado. A chave muda com bytes da fonte, intervalo, sobreposição, código ou ferramentas. Áudio e legenda podem mudar sem recodificar os clipes. A montagem ainda faz uma segunda codificação H.264. Não há medição de ganho de tempo. Recibos locais exigem confiança no escritor. Cancelamento cooperativo entre operações e timeout de 180 s por subprocesso de mídia. Não usar este cache nos caminhos com origin.json ou host animado.
2. **M5.** Qwen Base 0.6B por processo Python local em CPU, sem camada HTTP. Reduz armazenamento e evita abrir um serviço. Uso experimental com as duas referências sintéticas do teste anterior. A CLI confere o hash de todo o WAV antes de extrair 4,8 s e fornecer a transcrição ao modelo. Não aceita pessoas, URLs ou cadastro livre. O modo ICL usa áudio e texto. Sem ajustes de pesos ou perfis persistentes. Limite de 480 s, uma tentativa, texto via stdin, até 160 caracteres. O WAV 24 kHz gerado é normalizado, convertido para PCM16 mono 48 kHz e completado com silêncio até o quadro de saída. A referência e o texto não ficam no recibo. Diretório de saída privado obrigatório.
3. **M5 ASR.** Whisper Base local em CPU, janela curta de até 29 s e timeout de 180 s. O texto do JSON é sensível mesmo com o marcador review_required. Reter só no workspace autorizado. Os modelos usam diretórios locais com SHA-256 e modo offline das bibliotecas. A confiança no interpretador e nos pacotes continua necessária. Nenhum monitoramento de rede independente.
4. **M8.** Opção ilustrada original, sem retrato humano ou modelo facial. Formas desenhadas pelo código Python, cabeça, olhos e boca animados em função do tempo e da energia do áudio. 640 × 640 H.264 a 30 FPS. Cada quadro lê 1.600 amostras. Arredondar o último bloco para cima e limitar a montagem ao número de quadros do mestre. Não é lipsync fonético. A07 continua em aberto.
5. **M9.** O plano de cenas fixa o digest de cada voice.json e o texto associado. A montagem concatena as falas sem esticá-las e insere pausas em múltiplos de 800 amostras. O mesmo WAV governa o Studio e o host. Conferir o manifesto de origem, dimensões reais e declaradas, modelo de movimento, tempo e digest do WAV. Compor a cena de 1440 × 810 e a janela do host de 408 × 408 em 1920 × 1080. O AAC é copiado e a sequência de pacotes é conferida por hash. Guardar os digests do plano e da entrega fora das pastas editáveis. Não há assinatura de autoria. Não editar o plano ou fontes durante a execução.
6. **M10.** [Skill de prévia](../../plugins/narrated-demo/skills/narrated-studio/SKILL.md) disponível em código. A extensão da v1 e seu manifesto não foram alterados. Validação estrutural da skill com quick_validate.py, sem comprovação de descoberta no cliente. Desativação por abandono do caminho experimental, sem tocar nas gerações da v1.

## Ensaios reais

Ambiente de voz e restrições em [VOICE-ENV](../models/VOICE-ENV.md). Qwen oficial e tokenizador totalizaram cerca de 2,52 GB. Whisper Base adicionou aproximadamente 0,3 GB. As dependências dos ensaios ficaram em voice-env, ort120, qwen06 e whisper-base, fora do checkout. C passou de cerca de 10,25 para 5,32 GB livres na janela observada. Não atribuir toda a variação a um único pacote. Nenhum driver alterado.

| Tomada | Perfil | Processamento local | Quadros a 60 FPS | SHA-256 do WAV |
|---|---|---:|---:|---|
| voice-dora | Dora | 28,41 s | 293 | 51df8edef120610bbff18e262bd9f15f7124b48271f8483e8f382f7420a9381f |
| voice-alex | Alex | 27,89 s | 298 | a0c071d332d236fd2bb60ad43c9ca06e39b8cacbfdf07b573569f5c734290ab8 |
| voice-step2 | Dora | 29,11 s | 312 | 95a512b1a59da9af077b93eb7b8a144f495331b1bf337daa34db95f8d356e11a |
| voice-step3 | Dora | 31,48 s | 365 | d3a3a9d53c38f4f696c2e9e05cbd73be3365e6d6260d77172535631a800d1af9 |

As duas primeiras tomadas usam a mesma frase nova. A escuta por A00 distinguiu as vozes e reconheceu o roteiro. Comparação exploratória de cosseno entre embeddings do próprio Qwen, usando referências de 4,8 s e falas completas reamostradas a 24 kHz. A primeira amostra marcou 0,9906 com Dora e 0,9754 com Alex. A segunda marcou 0,9784 com Dora e 0,9895 com Alex. Diferenças pequenas, duas vozes e um avaliador não independente. Não são porcentagens de identidade. Sem critério perceptual de aceite ou generalização. Vetores não foram persistidos.

A00 executou voice_show.py com episode.json. Slides e master.mp4 vieram da demonstração fictícia anterior. Pausas de 20, 40 e 26 quadros. A saída Studio-2-Demo contém 844.800 amostras, 528 quadros de ilustração e 1.056 quadros finais (17,6 s). FFmpeg mediu −16,80 LUFS e −1,70 dBTP no MP4 de mesmo hash. A00 ouviu os quatro WAVs, o áudio final e conferiu seis quadros (55, 313, 500, 660, 665, 970). Captura, confirmação e slides visíveis. Sem inspeção audiovisual contínua, aprovação humana, aferição de fonemas, GPU ou certificação de realismo. Hashes finais e contraprovas em G01.

Whisper produziu cinco segmentos em transcript.json sobre o mestre com hash 2f437eea… . Comparação em minúsculas por palavras sem pontuação encontrou uma substituição em 41 palavras, “preenço” por “preencho”. As legendas aprovadas pelo roteiro foram preservadas. O ASR sugere tempos aproximados. Não inferir taxa de erro geral da amostra.

## Reprodução e testes

No workspace com os ambientes anteriores, definir RT para o runtime.json já verificado. A partir da pasta que contém repo, via PowerShell, sem alterar o PATH global, usar diretórios de saída ainda inexistentes. O ensaio usa PYTHONPATH de processo para o ONNX alternativo e PYTHONUTF8=1. A v1 fixada em ONNX 1.30.0 continua exigindo diagnóstico separado.

```powershell
$r = Get-Content -Raw $rt | ConvertFrom-Json
$app = 'repo/plugins/narrated-demo/app'
$env:STUDIO_RUNTIME = $rt
$env:PYTHONPATH = (Resolve-Path ort120).Path
$env:PYTHONUTF8 = '1'
$OutputEncoding = [Text.UTF8Encoding]::new($false)
$voice = './voice-env/Scripts/python.exe'
'Nesta apresentação, vamos combinar slides, voz e vídeo em um único projeto.' |
    & $voice -B "$app/voice_clone.py" Dora studio-project/narration.wav qwen06 nova-tomada --runtime $rt
& $r.python -B "$app/voice_show.py" episode.json nova-exibicao --runtime $rt
& $voice -B "$app/voice_asr.py" nova-exibicao/speech.wav whisper-base nova-transcricao.json
```

episode.json usa as tomadas preservadas com hashes fixados, não a nova-tomada. Para outro vídeo criar um plano com o texto exato e o novo digest do recibo conforme a skill. Não sobrescrever os registros. A regeneração pode alterar tempos e hashes. Os pesos, o ambiente completo e as referências não são distribuídos no Git.

Na raiz Git, python -B tools/check_inventory.py passou para 25 registros. python -B plugins/narrated-demo/skills/narrated-demo/scripts/test_pipeline.py executou 9 testes e o Python do runtime com -B -m unittest discover -s tests -p 'test_*.py' -v executou 37. Todos passaram com STUDIO_RUNTIME definido, incluindo controle de 31 quadros, WAV trocado, hashes divergentes, cache inválido e cancelamento. Timeouts de voz e ASR foram injetados nos testes unitários. A geração real ocorreu à parte.

## Pendências de decisão

M1/M8 seguem abertos para modelos faciais. A [seleção de pesos SadTalker](https://github.com/OpenTalker/SadTalker/blob/cd4c0465ae0b54a6f85af57f5c65fec9fe23e7f8/src/utils/init_path.py) permite safetensors. Mesmo assim o [pré-processamento](https://github.com/OpenTalker/SadTalker/blob/cd4c0465ae0b54a6f85af57f5c65fec9fe23e7f8/src/utils/preprocess.py) lê [similarity_Lm3D_all.mat](https://github.com/OpenTalker/SadTalker/blob/cd4c0465ae0b54a6f85af57f5c65fec9fe23e7f8/src/face3d/util/load_mats.py). O [extrator](https://github.com/OpenTalker/SadTalker/blob/cd4c0465ae0b54a6f85af57f5c65fec9fe23e7f8/src/face3d/extract_kp_videos_safe.py) inicializa alinhamento WFLW e detecção RetinaFace com pesos auxiliares. Direitos, proveniência, cadeia de carregamento e execução isolada em Windows para esse conjunto não estão qualificados. Não baixar ou executar por padrão. LongCat também não qualificado na RTX 4050 de 6.141 MiB. Próximo passo é qualificar um conjunto facial com licença e orçamento documentados e medir com personagem sintética. Permanecem pendentes prova de consentimento/revogação antes de qualquer perfil pessoal, revisão humana, pacote completo reproduzível, instalação e recuperação independentes e G02 para liberação.
