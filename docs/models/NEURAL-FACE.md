# M8 · Apresentadora neural local

## Decisão e fronteiras

A00 elevou o risco para revisão G01 por envolver identidade e mídia sintética. S26 examinou as alternativas e ressalvas de licenciamento. A00 implementou a integração S09 no processo opcional de geração, sem novo serviço. O produto continua experimental. A etapa é computacionalmente cara e a integridade do material é crítica. A falha deve interromper a exportação sem troca de modelo, voz ou identidade.

O Studio preserva o compositor ilustrado como padrão. Para esta prova, a mesma fala sintética Dora do checkpoint 5 dirige uma personagem adulta fictícia criada com ImageGen. Só são aceitos o PNG e o WAV específicos fixados em neural_face.py. Não há cadastro de pessoas, embeddings persistentes, download automático ou permissão para referências pessoais. O processo precisa de pasta privada confiável e runtime local de confiança. Hash não autentica o produtor. A implantação com perfis pessoais continua bloqueada até haver consentimento comprovável, revogação, retenção e exclusão.

O adaptador lê o recorte frontal já centralizado. Calcula pose e volume de aparência, altera pontos em 3D conforme energia e distribuição espectral do PCM e sintetiza cada quadro por redes de ajuste, transformação volumétrica e decodificação. Piscar e gestos de cabeça são procedurais. A abertura labial pode divergir de sons específicos. Não há análise de fonemas, treino ou ajuste de pesos. O artefato intermediário é vídeo mudo e o híbrido reaproveita o AAC original, legendas e timeline. O selo de apresentadora sintética fica visível na composição.

## Inventário adicional à matriz R01–R25

- [Ditto](https://huggingface.co/digital-avatar/ditto-talkinghead/tree/e4a2f60328ee7c32af585ac4b3cce299e4c8e254) da Ant Group e [redistribuição Voxta](https://huggingface.co/voxta/ditto-talkinghead-onnx/blob/930ae658ab5247e6209b21c4265cecf2a5b45610/NOTICE). Declaração Apache-2.0, com avisos de terceiros. Manter LICENSE e NOTICE junto aos pesos. Foram usados somente appearance_extractor, motion_extractor, stitch_network, warp_network_opset20 e decoder_fp16. Os dois últimos receberam adaptações do redistribuidor para GridSample e precisão. SHA-256 individuais em MODELS e no recibo. Os hashes de distribuição não atestam os dados de treino. Excluídos InsightFace, MediaPipe, HuBERT, difusão de áudio, objetos pickle e plugins binários. Não redistribuir pesos com o núcleo.
- [LivePortrait](https://github.com/KlingAIResearch/LivePortrait/blob/main/LICENSE) é referência da arquitetura. O controle de expressões considera a semântica de pontos observável no [editor de expressões](https://github.com/PowerHouseMan/ComfyUI-AdvancedLivePortrait/blob/main/nodes.py). Sem instalar esses projetos. A opção Ditto ONNX permite inferência com recorte manual sem carregar o detector do pipeline padrão.
- [ONNX Runtime DirectML 1.20.1](https://pypi.org/project/onnxruntime-directml/1.20.1/) cp312 win_amd64 da Microsoft, pacote MIT, SHA-256 4b9a9f8349d68eef947fc692b3572e7a6490cb95effb151ace1a6ffc15884940. Extraído isoladamente. Revisar termos dos binários DirectML antes de distribuição. [Configuração](https://onnxruntime.ai/docs/execution-providers/DirectML-ExecutionProvider.html) sequencial sem padrões de memória, CPU disponível para operadores não cobertos. O índice do adaptador depende da máquina. Python 3.12.10, NumPy 2.5.3 e Pillow 12.3.0 do runtime local. FFmpeg e FFprobe fixados pelo Studio.

## Repetição local com materiais preservados

A partir da área de trabalho acima de repo, com $rt apontando para runtime.json do ambiente previamente verificado e os artefatos fora do Git. Usar destinos inéditos. Conferir o recibo antes de aceitar seu hash. O digest do Studio está fixado para o projeto original. Não editar a lista de referências permitidas para processar outras identidades.

~~~powershell
$r = Get-Content $rt -Raw | ConvertFrom-Json
$app = 'repo/plugins/narrated-demo/app'
$env:PYTHONPATH = (Resolve-Path ort-dml).Path
& $r.python -B "$app/neural_face.py" face-onnx fixture.png Studio-2-Demo/speech.wav nova-face --runtime $rt --device 1
if ($LASTEXITCODE) { throw 'Falha de inferência' }
Get-Content nova-face/presenter.json
$receipt = (Get-FileHash nova-face/presenter.json).Hash.ToLowerInvariant()
$base = '94974de2b6400578805c75b0aa02c3c94cd8e1846395b2efeb56e92cfd60eee9'
& $r.python -B "$app/hybrid.py" Studio-2-Demo/project.json Studio-2-Demo/studio $base nova-face nova-entrega --neural-receipt $receipt --runtime $rt
~~~

Reservar 640 MiB livres além dos pesos e runtime. A interrupção normal limpa a pasta temporária. Uma queda abrupta pode deixar frames.rgb no diretório .face-*. Inspecionar antes de descartar. Para voltar ao fluxo ilustrado omitir a opção neural e usar a pasta de apresentador ilustrado. A v1 independe dessas pastas. Sem instalador, publicação, G02 ou aprovação para uso comercial.
