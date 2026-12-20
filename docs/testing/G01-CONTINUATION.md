# G01 · revisão independente da continuação

20/12/2026 · contrato G01 1.1.0 · consumidor A00. Base 69a411887e298be946f2e23f7f19623cf110342a, arquivos novos ainda fora desse commit. Conferência local do código e dos artefatos, com controles em memória. Sem rede, instalação, escrita em aplicação ou reexecução de modelos. O único arquivo produzido pelo revisor foi este parecer. Não constitui avaliação de release.

## M4 e M5

- A01 parcial. `git -C repo diff --diff-filter=DMR v1.0.0 --name-only` não listou modificações, remoções ou renomeações da v1. A instalação e as regressões não foram repetidas por G01.
- Cache. Inspecionei a chave de cenas, verificação de recibos, reaproveitamento seletivo, controle de cancelamento e testes. O cache exige diretório privado confiável. Um novo build não detecta substituição coordenada do clipe e recibo por outro escritor. O cancelamento por marcador opera entre etapas. Não cobre projetos com origem importada ou apresentadora animada.
- A04/A10 parciais. Recalculei os 11 hashes locais do Qwen contra o lock. `reference` aceitou os WAVs sintéticos exatos de Dora e Alex, devolvendo 460.800 bytes por referência e recusando ambos com perfis invertidos. A primeira amostra de Dora confere com o digest da frase e do adaptador, 234.400 amostras a 48 kHz incluindo 160 zeros finais. Uma lista fixa de fixtures não prova consentimento para pessoas reais. Qualidade de identidade, sotaque e ausência de tráfego do processo permanecem sem aferição independente.
- ASR. Conferi os 11 arquivos locais do Whisper Base contra o lock. `check_wav` calculou 17.600 ms. `segments` limitou 180 ms a 170 ms para o controle de duração e rejeitou sobreposição. O rascunho transcript.json coincide com o mestre e o adaptador. Cinco intervalos de 0 a 17.380 ms, com diferença de grafia em “preenço” frente a “preencho” do roteiro. Não substituir legendas pelo rascunho. Os testes de timeout usam simulação de subprocesso e não demonstram uma interrupção real de inferência.

## M8 e M9

1. Na rodada inicial, Hybrid-Dora preservou os cinco hashes de saída previstos no manifesto, fonte e vídeo do host. FFprobe contou 832 quadros H.264 a 60/1 em 13,866667 s. O AAC coincidiu com Studio-Dora. Em hybrid.py b40528a8, `check_host` aceitava largura declarada 123 para arquivo real de 640. Na revisão aae3c2d9 reproduzi a recusa de largura 123, FPS 30.0 e versão booleana, mantendo o controle válido. Também foram rejeitados tempo, hash do WAV e contagem de quadros incompatíveis.
2. Na composição Studio-Apresentadora, conferi os três textos, recibos, visuais, versões de adaptadores e hashes das saídas. Recompus em memória os PCM e pausas de 20, 40 e 26 quadros. Os 844.800 samples coincidem byte a byte com speech.wav. Fronteiras absolutas em 313, 665 e 1.056 quadros. Studio e entrega têm H.264 1920×1080, 60/1, 17,6 s e o mesmo AAC. A apresentadora ilustrada reage à amplitude com 30 FPS próprios. Não foi verificado sincronismo por fonemas, inferência facial ou realismo. A07 e a modalidade realista de A09 seguem em aberto.
3. A versão 92372875 de voice_show.py registrava os hashes de recibos sem uma expectativa anterior. A 09707504 exige take_sha256 no plano e verifica antes e depois da leitura. Testei os três registros de episode.json em memória, aceitos com digests originais e rejeitados com 64 zeros. Cada arquivo de Studio-2-Demo, salvo show.json, coincidiu por SHA-256 com o arquivo correspondente de Studio-Apresentadora. O plano deve permanecer confiável e ter seu hash preservado em separado. As entradas visuais não possuem pin antecipado no plano.

## Evidências

Comandos de leitura incluíram Get-Content, Get-FileHash, git status, git rev-parse, python -B - com hashlib, wave e funções dos contratos, ffprobe -count_frames e ffmpeg -map 0:a:0 -c:a copy -f hash -hash sha256 -. Conferi as ferramentas contra os hashes do manifesto antes de sondar os vídeos. Li test_scene_cache, test_presenter, test_voice_hybrid e test_voice_contracts. Não reivindico execução das suítes, escuta ou aprovação humana.

| Artefato | SHA-256 |
|---|---|
| scene_cache.py | a6c1b638f7566cff1f05ee09d6f55c4ee939ef9825c2e79587f7ff91663ab810 |
| presenter.py | f6c5c37da55e7038d6802045c890f89b162941aef0061181b983a81827804415 |
| voice_clone.py | 310b64fe83ead979294faff6f8b349618a31d3ba74912831af15e42bbff78552 |
| voice_asr.py | dd7ca91e60f72ac2317202ced046363526bdec42e543c7a55369651f0b4a36d0 |
| hybrid.py | aae3c2d9a12f3434efdc684a7606dcd6a16b74709265c2281c47c032f4ecee41 |
| voice_show.py | 09707504b03f1096ebe2bf1ea4d05f7234a73209d9b968d9e7b5dab46747184f |
| test_voice_contracts.py | 68f7355457ddc6e85a0996c8aa370b7111c095c36298957bcb523778a0579f1b |
| episode.json | 8f56431ac2a42f04ea4dcd143d161edff3b009a9f841d7065c1f58527fe07e9a |
| Studio-2-Demo/show.json | 3eb6dbeab632ef3542900c515e66f7647c794591df5d669d6dac441b3d157857 |
| speech.wav | 2f437eea299b73709c8a6bc2260956802733d26c804f6172b1b90207ead84a34 |
| transcript.json | 3050a3e3c3446ef44260a5efbbd17553827e51ab827fe12bab588ea0224a7915 |
| delivery/final.mp4 | 19b3febd0f6fb83e98a17b349826059efa6154fe3ed3c4edd9b98fed0a25dcdf |
| AAC sem recodificação | 4dedf477fab584f32a0b2636d1d121d4d5f685f0f7fa8fa3f5556862354938ec |
