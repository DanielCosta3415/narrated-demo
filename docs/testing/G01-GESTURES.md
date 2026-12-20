# M8 · Microexpressões e gestos de ombros

A00 retomou o checkpoint 13 no commit 6990770, 51 evidências sem divergência. Checkpoint 14 antes do render. A triagem de baixa confiança sugeriu requisitos. O escopo A07/A08 já estava definido. A00 implementou a opção local, S26 leu os quadros sem áudio e G01 revisou controles e proveniência. Mantida a referência acústica de S16. Sem mudança de modelo, serviço, instalação ou autorização para identidades pessoais.

## Experimento e reprodução

No [comando PT-BR](../models/PTBR.md), acrescentar `--gestures` e usar uma pasta nova. Continua obrigatório o retrato sintético de Dora. Omitir a opção para usar a direção anterior. O recibo do novo modo identifica ptbr_shoulders_v1 e o digest de upper_body.py. A trilha fonética permanece separada.

O ensaio de perturbação dos 21 pontos em três eixos não mostrou controle bilateral satisfatório. A alternativa aplica rotações locais suaves e expansão em profundidade às linhas inferiores do volume de aparência 3D antes da síntese neural. A interpolação trilinear sempre usa a fonte original. As 40 primeiras linhas ficam intactas nessa etapa. A saída do decodificador pode variar no rosto. A profundidade aprendida não é uma reconstrução anatômica calibrada.

Pausas orientam a elevação simulada da caixa torácica e breves desvios do olhar. A pergunta prepara o movimento das sobrancelhas antes da elevação assimétrica dos ombros. Picos de fala espaçados motivam acentos laterais. São gestos procedurais no enquadramento do busto. Mãos, braços, postura de corpo inteiro, respiração fisiológica e reconhecimento de emoções não foram demonstrados.

No ambiente do projeto, com as pastas originais e o runtime verificado, executar a partir da pasta acima de repo.

~~~powershell
& $r.python -B repo/tools/check_gestures.py Dora-Prosodia Dora-Gestos --runtime $rt
& $r.python -B -X utf8 repo/tools/check_ptbr_sync.py Dora-Gestos --runtime $rt
~~~

Os controles usam hashes dos renders preservados. Uma nova saída precisa de nova conferência. O comparativo coloca o checkpoint 13 à esquerda e a opção com gestos à direita.

## Evidências em 20/12/2026

| Arquivo local | SHA-256 |
|---|---|
| Dora-Gestos/delivery/manifest.json | c4cab811f10e71c3ac1074f929d85d96ad36718ca7c818923a66c2f9caea009f |
| Dora-Gestos/delivery/final.mp4 | 6b3850fcd3c2452b921eec7d2052d256bf86c60c9f33b703fe946ba5531ab18d |
| Dora-Gestos/host/presenter.mp4 | 5ca3a33a43c6b2975351487e305e319a28d52659ad27d3ed618af34b2703a732 |
| Dora-Gestos/Dora.mp4 | d7fc4ee9864353d34fa63e1fe26cf1a704bdbcd2d16f0016ed2a97332c2a529a |
| Dora-Gestos/Comparativo.mp4 | 448f12ec78728ae76e36d993af19b98d2e094aa41e90195c50f89f7241537804 |

- Duração 8,133 s, 244 quadros nativos a 30 fps e 488 na composição 1080p60. Render completo em 109,19 s. Maior leitura global de GPU em 51 amostras de Gestos-vram.csv foi 1.310 MiB, sem estimativa de pico exclusivo. FFmpeg decodificou as três saídas. AAC de todas igual ao anterior por hash de pacotes.
- Comparamos o contorno da roupa pela maior transição no canal vermelho em três faixas de 12 pixels no vídeo 512 × 512. Na pergunta, quadros 144 a 152, elevação mediana de 8 pixels em cada ombro e 2 na gola. Picos de 11 e 8 pixels nas laterais. Saltos máximos de 4 e 6 pixels no estimador de borda. Contraste, compressão e cabelo afetam a leitura. Não converter em deslocamento corporal físico.
- A00 inspecionou Gestos-revisao.png, Gestos-olhos.png e Gestos-cena.png. No quadro 146 há sobrancelhas mais altas e variação da abertura ocular. Roupa e luz permanecem coerentes nas amostras. Movimento dos ombros sutil no painel de 448 pixels. Avaliação humana de naturalidade e estabilidade contínua segue pendente.
- Na grade gesture-grid.png, S26 indicou reaberturas visíveis sem consultar a fala. A00 associou os quadros 14, 34, 80, 96 e 141 às cinco solturas de [S16](G01-PROSODIA.md). O quadro 96 tem fenda fina e foi registrado com confiança moderada. Mesmos índices observados no checkpoint 13. Desvio absoluto médio estimado de 9,8 ms nas cinco e 7,8 ms nas quatro da série histórica pareada. Resolução visual de 33,3 ms. Atraso global estimado de zero amostras e zero quadros na composição. Sem alegação de precisão subquadro ou generalização.
- G01 confirmou os sete arquivos de cada manifesto, PCM e trilha idênticos, controle de elevação de 8 pixels, rejeição de baixo contraste e valores inválidos, preservação do volume original. Não repetiu inferência ou decodificação. Após a observação do auditor, A00 vinculou a ordem aos dois hashes no verificador, repetiu a comparação real e confirmou a rejeição de ordem invertida e par duplicado.
- python -B tools/check_inventory.py conferiu 25 registros. Os 9 testes do pipeline v1 e 59 do Studio passaram com STUDIO_RUNTIME. Comparação DMR com v1.0.0 sem alterações. Sem publicação. Aceite restrito ao experimento. Próximo ensaio em roteiro reservado com pausas e outra cadência para detectar repetição excessiva antes de ampliar o enquadramento.
