# Edição, apresentações e composição

M1-S09 · Auditoria estática para A00 em 20/12/2026 · PARTIALLY_VERIFIED

Revisões obtidas com GitHub fetch_commit em HEAD. Os caminhos abaixo são relativos às árvores fixadas. Consulta de arquivos com fetch_file por SHA e comparação com compare_commits em ambos os sentidos. Nenhum pacote instalado, script de terceiros executado ou endpoint de voz acionado. R05 entra aqui só como contraparte de R04.

| ID | Código analisado | Termos ou contrato |
|---|---|---|
| R03 | [browser-use/video-use](https://github.com/browser-use/video-use/tree/43cfc566833548093455c9d4a46bd69913b7e552) | [LICENSE](https://github.com/browser-use/video-use/blob/43cfc566833548093455c9d4a46bd69913b7e552/LICENSE) |
| R04 | [SafeMantella/local-video-use](https://github.com/SafeMantella/local-video-use/tree/b9d38e8a8e97b239a8274bbb589f3954f3807f2d) | [LICENSE](https://github.com/SafeMantella/local-video-use/blob/b9d38e8a8e97b239a8274bbb589f3954f3807f2d/LICENSE) |
| R05 | [debpalash/VoiceStudio](https://github.com/debpalash/VoiceStudio/tree/9a4bdeb85c02bdc60c7f1378c03da728a2177d3e) | [docs/api-auth.md](https://github.com/debpalash/VoiceStudio/blob/9a4bdeb85c02bdc60c7f1378c03da728a2177d3e/docs/api-auth.md) |
| R08 | [michael-borck/slide-stream](https://github.com/michael-borck/slide-stream/tree/e3b6c3ae9044f925838a87ae16be8a4a230cc577) | [LICENSE](https://github.com/michael-borck/slide-stream/blob/e3b6c3ae9044f925838a87ae16be8a4a230cc577/LICENSE) |
| R15 | [remotion-dev/remotion](https://github.com/remotion-dev/remotion/tree/f7bf0e882db6f7b06e0069bb418c6792f1ec2473) | [LICENSE.md](https://github.com/remotion-dev/remotion/blob/f7bf0e882db6f7b06e0069bb418c6792f1ec2473/LICENSE.md) |
| R16 | [ManimCommunity/manim](https://github.com/ManimCommunity/manim/tree/637c86fd63af247eee6adde55fb9280a8e2ac422) | [LICENSE](https://github.com/ManimCommunity/manim/blob/637c86fd63af247eee6adde55fb9280a8e2ac422/LICENSE) |
| R17 | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/1bdf01f41ccef250a623749bc37160789a627c18) | [LICENSE](https://github.com/heygen-com/hyperframes/blob/1bdf01f41ccef250a623749bc37160789a627c18/LICENSE) |

## R03 e R04 · REFERENCE_IMPLEMENTATION para ambos

Ambos MIT, Python ≥3.10, versão declarada 0.1.0, Pillow, NumPy, Matplotlib, FFmpeg e FFprobe. Manim opcional. O [fork](https://github.com/SafeMantella/local-video-use/compare/43cfc566833548093455c9d4a46bd69913b7e552...b9d38e8a8e97b239a8274bbb589f3954f3807f2d) tem 11 commits próprios e está cinco atrás. Base comum 92c2b34e44c205cbc2acae7f6ca7c1c219d5dd66. O diff desde a base conta 18 caminhos no fork e oito no upstream. O nome e a versão do pacote não bastam para identificar o contrato.

| Fronteira | R03 | R04 | Consequência para o Studio |
|---|---|---|---|
| helpers/transcribe.py | requests, ElevenLabs Scribe v1, chave externa, palavras, eventos e diarização | urllib, VoiceStudio, diarização opcional pyannote.audio com termos e token próprios | Evitar upload e manter identificação de falante opcional |
| Faixa de áudio | --audio-track com índice a partir de zero, verifica silêncio, cache distingue faixa | extração mono 16 kHz sem seletor equivalente | Alto impacto em captura OBS com microfone separado. Exigir mapa explícito antes do ASR |
| helpers/transcribe_batch.py | 4 trabalhadores por padrão | 1, cache por nome do arquivo sem extensão | Limitar concorrência por modelo. Nome igual não prova áudio igual |
| helpers/render.py | probe_source_fps, primeiro clipe ou 24, parse_fps racional e substituição explícita | source_fps, menor taxa das fontes usadas se omitida | 30 e 60 fps podem produzir movimentos diferentes conforme ordem. Definir saída expressamente |
| Orientação | lê rotação de metadados | não tem o mesmo ajuste | Testar celular com orientação de 90° antes de calcular enquadramento |
| Legendas | resolve_subtitles_path rejeita arquivo solicitado ausente, chunk_words agrupa palavras | resolve_path e teste de existência admitem composição sem legenda | Falhar se legenda obrigatória sumir. Conferir cobertura após o corte |
| Testes | tests/test_render_{captions,fps,orientation}.py encontrados | três caminhos sem conteúdo recuperado, ausentes da contribuição do fork | Reproduzir os casos no núcleo, sem inferir cobertura total |
| pyproject.toml | requests e librosa declarados | removidos, extra diarize | Não inferir compatibilidade de todos os auxiliares por instalação bem-sucedida |

### EDL e controles de edição

Em helpers/render.py, sources associa nomes a caminhos e ranges ordena os segmentos com source, start e end em segundos de origem. Overlays usam file, start_in_output e duration em segundos de saída. Grade aceita preset, auto ou filtro FFmpeg livre. O render extrai segmentos com fades de áudio, concatena e aplica sobreposições antes de queimar legendas. Há modos draft e preview. Os módulos helpers/grade.py e helpers/timeline_view.py têm o mesmo conteúdo nas duas revisões consultadas. SKILL.md atribui ao agente a escolha editorial de cortes e a revisão de quadros nas fronteiras. R03 orienta até três revisões com janela de ±1,5 s. Isso não comprova autoavaliação perceptual automática.

R04 acrescenta helpers/verify_transcript.py para comparar palavras e silêncios e retranscrever intervalos, e helpers/cadence_audit.py para apontar lacunas entre estímulos visuais. Essa heurística pode penalizar uma pausa didática apropriada. helpers/pack_transcripts.py organiza o material para leitura do agente. Os guias install.md e SKILL.md requerem adaptação a Windows, sobretudo disponibilidade de zscale para HDR, fontes e capacidades do binário. Não transportar instruções de instalação, chaves, comandos, filtros livres ou recursos externos para o plugin.

**Contrato proposto de importação.** Preservar mídia original. Resolver somente IDs locais previamente validados. Aceitar intervalos finitos semiabertos dentro da fonte. Converter cada fronteira uma vez para a base racional do projeto. Por exemplo, recortar [2,5) e [8,10) produz cinco segundos. Um evento a 8,25 s pertence a 3,25 s da saída. Clipar legendas nas fronteiras e recalcular overlays de saída após editar. Reter a EDL original e hash da mídia. Rejeitar tipos incompatíveis, filtros arbitrários, URLs e recursos ausentes antes de processar. A trilha definitiva não pode receber os fades de uma segunda composição.

### Contrato de voz observado no consumidor R04

- helpers/transcribe.py, run_asr envia POST /v1/audio/transcriptions multipart com arquivo, model=whisper-1, response_format=verbose_json, timestamp_granularities[]=word e idioma opcional. Timeout urllib de 3600 s. Espera words com word, start e end. _clean_words substitui word por text, converte tempos para float, descarta palavras vazias e limita a duração a dois segundos. Preservar tempos originais separadamente. Uma lista vazia após filtragem deve bloquear alinhamento automático.
- helpers/voicestudio_tts.py, speak envia POST /v1/audio/speech em JSON com model=tts-1, input, voice, response_format, speed e language opcional. Recebe bytes de áudio. Timeout de 1800 s. Esses nomes de modelo não comprovam o motor efetivamente carregado nem clonagem.
- Endereço padrão 127.0.0.1:3900 substituível por VOICESTUDIO_URL. Os clientes não incluem Bearer. R05 docs/api-auth.md e docs/speech-platform.md descrevem isenção em loopback. Uma ponte Docker pode apresentar o cliente como remoto e exigir autenticação. Nesse caso esperar 401, sem tentar nova origem. Não propagar mensagens HTTP brutas para logs, pois podem carregar texto privado.

**Condição de habilitação.** Verificar com serviço local real e áudio fictício que o modelo ativo devolve palavras com limites válidos, PT-BR aceitável e áudio decodificável. Recusar proxy, redirects e host remoto. Definir prazo total e limite de bytes. Em timeout após envio marcar efeito desconhecido, reconciliar o job antes de qualquer repetição e descartar resultados tardios após cancelamento. Um timeout de socket não garante cancelamento no servidor. Sem webhook nesta fronteira. Nenhum teste HTTP executado.

## R08 · REFERENCE_IMPLEMENTATION

SlideStream MIT. src/slide_stream/cli.py aceita Markdown e PowerPoint, usa notas como roteiro e permite escolher slides com avatar. Há opção de reaproveitar um clipe do apresentador. A sincronização labial requer regeneração quando a fala muda. src/slide_stream/slide_render.py usa soffice headless para PPTX → PDF com timeout e pypdfium2 opcional para rasterização. pyproject.toml contém Python ≥3.10, python-pptx, extras como Kokoro e configuração pytest. README declara Windows, Linux e macOS. Adotar primeiro imagens pré-renderizadas e notas por slide, com encaixe proporcional e região livre para legendas. Depois comparar PDF de referência e quadro por página, testar fontes ausentes, notas vazias e quantidade divergente. Rasterização perde animações. Isolar documentos ativos e não executar macros.

## R15 · REJECTED_WITH_REASON

Remotion oferece composição em React e renderização parametrizada. packages/renderer/src/render-media.ts trata navegador, cancelSignal e integração FFmpeg. [Termos oficiais](https://www.remotion.dev/license) e LICENSE.md da revisão limitam a gratuidade a indivíduos, empresas lucrativas com até três empregados, entidades sem fins lucrativos e avaliação ainda não comercial. Elegíveis podem criar vídeos comerciais. Há proibição de copiar ou modificar para vender, alugar ou licenciar derivados do Remotion. Fora da elegibilidade exige licença empresarial. Reavaliar em mudança de versão, inclusive 5.0. Essa dependência obrigatória conflitaria com a meta de gratuidade sem restrição de porte. Não redistribuir código nem presumir licença MIT. Sem parecer jurídico ou teste do renderer.

## R16 · OPTIONAL_PROVIDER

Manim Community MIT. manim/scene/scene.py implementa Scene.render e Scene.play com Cairo ou OpenGL. pyproject.toml exige Python ≥3.11, ManimPango e Pycairo, inclui configuração pytest. [Documentação](https://docs.manim.community/) e README descrevem CLI para gerar clipe de cena Python. Útil em fórmulas e diagramas técnicos. Reservar processo e dependências separados e importar vídeo apenas após conferir duração, FPS e legibilidade. Código Python de terceiros constitui execução arbitrária. Aceitar apenas cenas próprias revisadas. Fontes, TeX quando necessário e suporte Windows do conjunto ainda não validados.

## R17 · OPTIONAL_PROVIDER

HyperFrames Apache-2.0. packages/cli/package.json requer Node ≥22.19, Puppeteer e ferramentas de build com Bun, testes Vitest. packages/cli/src/commands/render.ts declara composição HTML, resolução, FPS e exportação MP4, MOV, WebM, GIF e sequência PNG RGBA. README descreve legendas animadas e uso por agentes. O CLI pode gerar uma camada temporizada para o FFmpeg quando transições básicas forem insuficientes. Preferir quadros indexados com transparência validada. Exigir HTML revisado e assets locais sem rede, conferir fontes e primeiro e último quadros. Não executar scripts provenientes da apresentação. Serviços HeyGen, pesos, recursos baixados e termos dos assets exigem avaliação separada. Operação offline completa e desempenho Windows não medidos.

## Saída do handoff

Os seis projetos têm disposição técnica proposta. Nenhuma integração de terceiros está aprovada por este documento. Prioridade para EDL mínima própria e FFmpeg existente. Regressões a verificar incluem legenda ausente, FPS fracionário, mídia rotacionada, troca de faixa, cache por conteúdo e erro de provedor. Estados de testes externos, consumo de hardware e compatibilidade audiovisual ponta a ponta permanecem NOT_VERIFIED. A00 deve confrontar essas fronteiras com contratos e artefatos locais antes da adoção.
