# M8 · Alex e Dora como apresentadores virtuais em PT-BR

Em 20/12/2026 A00 retomou o checkpoint 50 na revisão 7c97d52. As 78 evidências e os sete hashes de Pincel conferiram. O documento mestre já lido manteve o SHA-256. O roteador classificou o trabalho como médio. A00 tratou o vínculo entre identidades como risco que exige verificação independente. Checkpoints 51 antes da síntese, 52 antes da renderização e 53 antes das regressões finais. Sem publicação, instalação, serviços de inferência remotos ou uso de pessoas reais.

## Identidade e compatibilidade

O [adaptador PT-BR](../models/PTBR.md) usava a voz do plano, mas só admitia a Dora no vídeo. Agora host_profiles.py define os dois perfis fictícios e os respectivos hashes de retrato, tipos de recibo e identificação visível. O adaptador valida o hash dos bytes antes de interpretar o JSON e usa o mesmo documento para voz e retrato. Cada tomada continua sujeita a validação de perfil, texto, modelo, PCM e recibo. Não há escolha livre de rosto, substituição automática de voz ou troca de personagem durante o vídeo. Os hashes pressupõem uma origem local confiável.

| Perfil | PNG aprovado | Tipo do recibo |
|---|---|---|
| Alex | Alex-sintetico.png | synthetic_alex_ptbr |
| Dora | fixture.png | synthetic_dora_ptbr |

O retrato fictício do Alex foi criado para o ensaio com o gerador de imagens integrado, sem foto de referência. Os dois PNGs e as vozes de referência ficam no ambiente privado fora do Git. Uma imagem nova, ainda que visualmente parecida, terá hash diferente e será recusada. A CLI histórica de neural_face.py segue presa ao ensaio original da Dora. Para os dois perfis use ptbr_show.py. O compositor ilustrado e o comando de narração da v1.0.0 permanecem disponíveis.

## Reprodução local

A partir do diretório privado acima de repo, use o runtime aprovado em $rt, os modelos já verificados e pastas de saída novas. Os hashes nos exemplos correspondem às tomadas originais. Para recriar a voz, use o [procedimento Qwen local](CONTINUATION.md) com Alex e e2e-ort120/Alex/narration.wav. Confira os novos recibos e hashes antes de qualquer montagem. Os textos das tomadas AlexM8-0, AlexM8-1 e AlexM8-2 são, na ordem, “O pincel fino deixa um traço leve no papel.”, “O pincel largo espalha a tinta por toda a página.” e “Posso usar o pincel fino? Sim.”. As pausas adicionais são 18, 17 e 16 quadros a 60 Hz.

~~~powershell
$r = Get-Content $rt -Raw | ConvertFrom-Json
$env:PYTHONPATH = (Resolve-Path ort-dml).Path
& $r.python -B repo/plugins/narrated-demo/app/ptbr_show.py Alex-M8.json a047460dc8c7cdc8622ed7b464da2fe13622559603ce4b7361f9000849202cc2 face-onnx phones Alex-sintetico.png Alex-Foco --runtime $rt --device 1 --emphasis --visuals e111c3b3ad507b7850a1a87550ad6cba5d2214ca47183edb24376e302cfa2e53 4cbfbeacbb3cdccd28619daea6d2f42cc8c26ac357ac4ff613633b533aeca8c2
& $r.python -B repo/plugins/narrated-demo/app/ptbr_show.py Alex-Resposta-M8.json daafa457f965fbcc39354600bf61540eca155d8ac15194e21783fa712e552ce3 face-onnx phones Alex-sintetico.png Alex-Resposta --runtime $rt --device 1 --replies --smooth --visuals e111c3b3ad507b7850a1a87550ad6cba5d2214ca47183edb24376e302cfa2e53
& $r.python -B repo/plugins/narrated-demo/app/ptbr_show.py Dora-Regressao-M8.json eb20cd7a175a631ac568fe25dd417eb9a055bfbaf5956b51a6c79ed893f37056 face-onnx phones fixture.png Dora-Regressao --runtime $rt --device 1 --emphasis --visuals 052ccfa1ef9ef074f9676490ab053b378cf89c92398b3a48326be45de2f3fef2
~~~

## Verificação independente

A00 integrou os perfis e executou a inferência DirectML. O especialista de QA comparou 75 quadros por perfil em dez configurações com os mesmos sinais sintéticos. Incluiu o modo fonético básico, gestos, cadência, diálogo, respostas curtas, postura, suavização, retomada, ênfase e respostas suavizadas. Os controles coincidiram entre os perfis. A análise fonética, o retrato, a codificação e a composição foram simulados nesses testes. A troca de voz foi recusada nos dois sentidos. G01 verificou a rejeição de retratos trocados, a seleção de selo e a admissão das 256 combinações de opções com resultados iguais entre perfis. G01 destacou que host_profiles.py deve acompanhar o próximo commit. O empacotador usa a árvore de arquivos do commit.

A00 renderizou dois ensaios do Alex e uma regressão da Dora. No Alex com ênfase houve destaques nos quadros 16, 56 e 152 e uma retomada no 100. A reprodução dos controles com e sem ênfase preservou os alvos labiais e o fechamento vertical das pálpebras. No Alex com respostas suavizadas, a janela de aceno afirmativo foi de 2,012 a 2,698 s. A regressão real da Dora usou “Abra o mapa.”, sem destaque elegível. Não houve renderização individual dos dez modos.

S16 anotou os dois WAV dos pincéis sem consultar vídeo nem alinhamento. S26 indicou as colunas 5, 6, 2, 5, 5, 5 e 5 das sete janelas de oito quadros sem consultar os tempos. A00 usou os índices iniciais 6, 62, 70, 99, 123, 141 e 154, com 3,1 s de deslocamento na segunda tomada. Os tempos são locais e a resolução da imagem é de 33,3 ms.

| Palavra | Soltura acústica em ms | Quadro a 30 Hz | Imagem menos áudio em ms |
|---|---:|---:|---:|
| pincel fino | 321 ± 3 | 10 | +12,3 |
| papel, primeiro /p/ | 2206 ± 2 | 67 | +27,3 |
| papel, segundo /p/ | 2374 ± 3 | 71 | −7,3 |
| pincel largo | 321 ± 3 | 103 | +12,3 |
| espalha | 1131 ± 5 | 127 | +2,3 |
| por | 1722 ± 3 | 145 | +11,3 |
| página | 2170 ± 4 | 158 | −3,3 |

A primeira abertura nas últimas três linhas foi discreta. O quadro seguinte é mais evidente. A terceira janela tem apenas um quadro inicial fechado. São sete observações dirigidas, sem estimativa de precisão geral. S26 observou dentes pouco definidos e estabilidade visual nas nove amostras estáticas. A naturalidade e a semelhança vocal não têm aceite humano. Whisper Base reconheceu a pergunta e o “Sim.”. No primeiro ensaio transcreveu “deixe” por “deixa”, “largos palha” por “largo espalha” e omitiu o artigo antes de “página”. As legendas mantêm os roteiros originais.

## Entregas corrigidas

A fonte embutida exibia um quadrado no lugar de É. A00 aumentou a identificação de 20 para 24 px e desenhou o acento sobre a letra base nos dois selos. Após validar os manifestos originais e seus arquivos, A00 recompôs as três entregas com hybrid._compose em novas subpastas final. As saídas originais em delivery e os respectivos show.json documentam o ensaio anterior à correção. Os manifestos em final são os válidos para os vídeos abaixo. Novas execuções do código corrigido já geram o selo em delivery.

A00 conferiu os arquivos listados nos três manifestos finais, os selos gerados, a identidade dos pacotes AAC, legendas, trilhas e linhas do tempo com as primeiras versões. A verificação da montagem indicou zero amostras de atraso global de áudio e zero quadros de atraso do painel em todos os vídeos. O rosto nativo é de 512 × 512 a 30 Hz e a entrega é 1920 × 1080 a 60 Hz. Os três ensaios têm respectivamente 362, 180 e 80 quadros de entrega.

| Arquivo privado | SHA-256 |
|---|---|
| Alex-sintetico.png | 3116792ab58444cc7ed7b98b44ec672428f0b9f8643479bbd8fa3fbc16bbacfa |
| fixture.png | 1f7b285f229debfa626144adf5193564ee66fb2a37a3d2f833a1f59fb5c0dfe1 |
| Alex-Foco/final/manifest.json | 186ae176032944412c5f7e6c4bbef3a31f87999ea2c2f86b73264f5ecb2f70ed |
| Alex-Foco/final/final.mp4 | dd88cd032c81bebccf1d8fcbda15a7d08dcef08c75ddf84e31d2a611a2d40048 |
| Alex-Resposta/final/manifest.json | e14e8b23645c3233fb3b2cf1e9a394d83125436eeee1440bcb5acf4cd71115f5 |
| Alex-Resposta/final/final.mp4 | 4783b4e5ab7f2f49e8b299b8f5c9502b1bd3f06b53aa92b5289b52cfe4a6d82b |
| Dora-Regressao/final/manifest.json | 0e19715c92481c5183e836c7fe9bf617ae4a74811b8deed657be8561d2a3ec18 |
| Dora-Regressao/final/final.mp4 | c26cfff7a0ffe45128d2200d192ea0984449b0e522202b559db71c1762fd6b68 |
| Alex-ASR.json | 72df7988f7323187ef54ed00fc587ba215c38d6b039aefd71739ad644ce99ee6 |
| Alex-Resposta-ASR.json | c92b9e3a19823418749434e4cf701f8e5e82fefa08fb4cb2063988a86cf1499f |

O Python do runtime com STUDIO_RUNTIME e -B -m unittest discover -s tests -p 'test_*.py' passou em 102 testes após o ajuste de acento. O script plugins/narrated-demo/skills/narrated-demo/scripts/test_pipeline.py passou em nove testes. Nenhum arquivo da v1.0.0 foi modificado, removido ou renomeado. A00 conferiu os 25 registros do inventário sem nova auditoria de licenças. Sem empacotamento, reinstalação ou G02. Próximo ensaio recomendado com locução mais longa, comparação de dicção e avaliação humana de movimento e voz.
