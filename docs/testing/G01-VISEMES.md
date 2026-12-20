# Evidências M8 · 20/12/2026

A00 retomou o checkpoint 7 em 55f9db59e0602698702c57b72abb60f09b8f1aba, 37 evidências sem divergência. Documento mestre inalterado. Checkpoint 8 anterior ao processamento longo. A triagem de baixa confiança sugeriu S02. A00 reteve o desenvolvimento local com escopo definido por A07/A08 e elevou a revisão para G01 por identidade e proveniência. Sem alteração de UI, banco, infraestrutura, instalação ou publicação. [Método, dependências e reprodução](../models/VISEMES.md).

## Saídas locais fora do Git

| Caminho | SHA-256 |
|---|---|
| Viseme-Host/presenter.json | 2b2aa6044ed9e14ef21a4c3c779ef4984d82942595c1be2ef199837a226860bd |
| Viseme-Host/presenter.mp4 | c9738e6c209d43ba65a3d33d4c44651d52a2cc490694825879fac761fbbe4cd5 |
| Viseme-Host/phones.json | 02812fdf38cddd898cf9b924f435a12270afcb0348f89cd7d01664f755bfbd2e |
| Viseme-Demo/manifest.json | dd70469f21fe3b29d77b61aeb8ec4deedd4ca36d30bc3cab5dc1502f2da10899 |
| Viseme-Demo/final.mp4 | f46163f7236003e2ff83f4f016d1da8b78f6a4460dc3874fb24ce61fa5d982eb |
| Dora-Visemas.mp4 | 6ff9b26299556536410b7e4f0af764ee3bb5df706066f24b5c950be2f34072a6 |
| Comparativo-Dora.mp4 | a8d47100e30bc959fbedcb491ca509065e29177543fe520ad484493e62386125 |
| viseme-vram.csv | a2e93019ebbb5331f5c554457368ea2bf25338d9252a8ed38c4f0fba66ad1cc7 |

## Verificações de A00

- Render local em 205,58 s incluindo acústica, rosto e codificação. Maior uso global observado da GPU 1.310 MiB em 98 medições, sem estimar pico exclusivo. 528 quadros nativos 512 × 512 a 30 fps. Composição 1.056 quadros 1080p60. A cópia avulsa e o comparativo lado a lado a 30 fps foram decodificados integralmente, início zero e 17,6 s em ambas as trilhas. AAC dos três arquivos idêntico ao de origem por hash de pacotes 4dedf477fab584f32a0b2636d1d121d4d5f685f0f7fa8fa3f5556862354938ec.
- Comparação pelo tools/check_face_demo.py com --baseline Neural-Host. Média de pixels escuros na região labial nas 11 âncoras bilabiais CTC passou de 94,00 para 64,09, com redução em 10 e aumento em uma. Nas 25 vogais do grupo A passou de 107,40 para 139,96. Para I, U e FV passou respectivamente de 93,61 para 90,83, de 94,21 para 53,58 e de 75,10 para 75,00. Não há sustentação para alegar melhora uniforme. A correlação máxima com RMS entre −6 e +6 quadros ficou em zero deslocamento, caindo de 0,8354 para 0,5150. O novo controlador prioriza a forma da boca mesmo em sons fortes. O índice não determina erro de sincronismo em ms.
- Inspeção amostral viseme-review.png nos quadros 17, 67, 80, 269, 305 e 524. Há fechamento dos lábios, variação de abertura, piscada e sorriso final discreto. Identidade visual, luz e roupa estáveis nas amostras. Mãos fora do quadro. viseme-scene.png mostra o quadro 456 do híbrido com selo sintético. Escuta, naturalidade em movimento contínuo e alinhamento com anotações humanas permanecem sem aceite.
- python -B tools/check_inventory.py confirmou 25 registros. python -B plugins/narrated-demo/skills/narrated-demo/scripts/test_pipeline.py passou 9 testes. Python do runtime com STUDIO_RUNTIME e -B -m unittest discover -s tests -p 'test_*.py' passou 43 após a correção. git diff --diff-filter=DMR v1.0.0 --name-only vazio. Recibo e entrega do checkpoint 7 mantiveram os hashes. Reinstalação da v1 não repetida.

## G01 e decisão

G01 revisou neural_face.py 24cff9dd, visemes.py a9f44e1f e hybrid.py 916e6bdb. Confirmou 177 emissões, uma inserção de roteiro, 12 grupos e abertura programada zero em 12 eventos bilabiais. Reproduziu aceitação de pINVALID a 1 ms com recibo recalculado e explicitamente confiado. A00 restringiu a composição à trilha aprovada. G01 repetiu o controle em hybrid.py b8747038, aceitou a trilha real, rejeitou a substituição e verificou os sete arquivos do manifesto, origem e renderizadores. Não repetiu inferência ou avaliação perceptual.

Aceite de A00 limitado ao experimento. Próxima obrigação de M8 é obter referência independente anotada por som, avaliar desvios e transições com material sintético diverso e qualificar a revisão de novas trilhas. O modo permanece restrito ao WAV e retrato de teste e pode rejeitar outra plataforma que altere os picos do modelo. Sem G02 ou liberação.
