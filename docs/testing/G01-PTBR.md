# A00 · M8 · 20/12/2026

Origem 55cf09c, checkpoint 9 sem divergências em 41 evidências. Checkpoint 10 antes do primeiro render. Roteador com baixa confiança recomendou triagem S02. A00 manteve o escopo já especificado A07/A08/A10 e implementou a adaptação local. S16 produziu a referência textual sem acesso às previsões e G01 revisou código e integridade por risco de proveniência. Sem mudança de plataforma, v1 ou publicação. Sem G02.

## Evidências locais

| Arquivo | SHA-256 |
|---|---|
| BR-plan.json | 83e4b1506b3732c01cde2c9ddc03a0af79edac56cd5f39841c4cc31049b7143b |
| BR-Final/show.json | bac6ca0eb052a83e401d2f66831f6d12d49afaf636b985aedcfdb10c642b8c7f |
| BR-Final/host/presenter.json | 6c62b686225e2b5b51270826cc0f5a5fe738d7efc29989c0d7ce6917de2cac1f |
| BR-Final/host/phones.json | bcc23da4951e9268a50459a0c9892cd9fe6fdbc663f66fd59c5cc1e19ae96070 |
| BR-Final/delivery/manifest.json | d5b13d7c407ab5a96e44d102d12f1f752f6d1edd57a367c714df5520b197da4c |
| BR-Final/delivery/final.mp4 | 84988783dba1b43adcfed8045a503dc3828898e09c9dcc2a59a95e18b4f6bd00 |
| Dora-PTBR.mp4 | fad90aff293b4da6a73c9dcba989a7a0e05bef80daea03ff6e55d3cd17db1887 |

## Execução

A00 gerou duas tomadas Qwen locais. Whisper-base recuperou as 18 palavras em BR-check0.json e BR-check1.json, com pontuação divergente na segunda. A pergunta no roteiro prevaleceu. BR-Show foi o primeiro render de desenvolvimento. BR-Final incorpora as correções. Geração a partir das tomadas em 104 s. Maior leitura global da RTX 4050 em 49 amostras de BR-vram.csv foi 1.310 MiB. Não mede pico exclusivo.

Duração 8,133 s, rosto 244 quadros nativos 512 × 512 a 30 fps e composição 488 quadros 1920 × 1080 a 60 fps. FFmpeg conferiu decodificação, AAC mono 48 kHz e cópia avulsa H.264/AAC, início zero. Hash AAC comum 9412e9edf84e9ec50e789beed2ed57a8ca8d8a3600ba2d50c6402cedf365c392. Loudnorm mediu −15,87 LUFS e −1,70 dBTP. Avatar avulso gerado com -map 0:v -map 1:a -c copy a partir do apresentador e da entrega.

BR-review.png e BR-scenes.png mostram oito amostras do rosto e duas da composição. Há variações de olhos, lábios e cabeça, com roupa e luz estáveis nas amostras. Mãos fora de cena. Slides reaproveitados como apoio genérico, não ilustram cada palavra. A fala menciona nome e o formulário mostra descrição. A numeração 01 e 03 vem do vídeo anterior. Não usar como prova de execução do formulário.

## Cobertura e revisão

Com o ambiente de [PT-BR](../models/PTBR.md), executar o Python do runtime com -B repo/tools/check_ptbr.py BR-plan.json phones e repetir com episode.json. As posições por palavra dos três grupos conferiram nas cinco cenas. Novas falas com 9 MBP, 4 FV e 2 AO. Anteriores com 11, 10 e 4. As cinco tomadas separadas dispensaram a correção temporal de preencho. A primeira execução do controle encontrou um erro de indexação da referência, corrigido conferindo a palavra voz no índice 6, antes de e. Não é avaliação cega de generalização. O texto participa da inferência.

Nos 69 eventos novos, 66 preservaram classes CTC e 3 foram mapeados, nenhum interpolado. A categoria crua incluiu um m extra no fim de botão. No recorte 64 × 36 em (228,276) do vídeo nativo, média de pixels abaixo de 55 em cinza de 61,11 nas nove bilabiais e 134,86 nas sete vogais A. Medida descritiva sujeita à pose. Sem precisão temporal em ms, avaliação humana de pronúncia ou garantia de naturalidade.

G01 reproduziu o limite de 64 KiB da trilha e a ausência de vínculo prévio dos visuais no primeiro render. Após correção, testou a leitura de 69.508 bytes, rejeição de 524.289 e troca de imagens. Conferiu sete saídas, vínculos, recibos históricos 7 e 9, referência S16 e reconstituiu 39 e 30 eventos dos picos salvos, sem reexecutar redes ou avaliar percepção. Aceite A00 restrito à demonstração.

Regressão com python -B tools/check_inventory.py (25 registros), python -B plugins/narrated-demo/skills/narrated-demo/scripts/test_pipeline.py (9) e Python do runtime com STUDIO_RUNTIME e -B -m unittest discover -s tests -p 'test_*.py' (50). Todos passaram. Sem alteração, remoção ou renomeação de arquivo da tag v1.0.0. M8 segue aberto para anotações de tempo independentes, outras pronúncias e julgamento perceptual.

## Edição entregue · Dora-Studio

A00 substituiu os slides após a revisão visual de BR-Final. BR-edition.json usa BR-slide1.png e BR-slide2.png com nome fictício, botão e confirmação, numerados 01/02 e 02/02. Repetição em 102,28 s. O analisador de referência passou também para esta edição. Os 488 quadros passaram no QA e as amostras de Dora-Studio-review.png conferem com a fala. A trilha de eventos e os picos são idênticos aos de BR-Final. O envelope JSON difere pelo hash do plano. PCM e AAC idênticos. Os vídeos do rosto têm bytes diferentes e SSIM global 0,992133 pelo FFmpeg. Não há garantia de determinismo binário. A revisão independente acima cobre o código e BR-Final. A00 verificou a edição com os novos slides.

| Caminho | SHA-256 |
|---|---|
| Dora-Studio/show.json | 930f2f3406ff292a6d51efb12241488d3a282b8d5d0721a5738d1a5e4b2c962f |
| Dora-Studio/delivery/manifest.json | befd041e4ef18c66d03939f23eec8f8af1eea7839881ff1be2408d53305522e4 |
| Dora-Studio/delivery/final.mp4 | 96a7092c5521b5e58221ae012b89f99aa0ab57d2ad2cfcc7926867280fcbb0e0 |
| Dora-Studio/Dora.mp4 | 4c6771052c6294e84548fee239fcf6d147618cb8d4bac2afd91cb5ef3d76849b |
