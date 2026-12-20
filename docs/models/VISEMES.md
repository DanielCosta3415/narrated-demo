# M8 · Fonemas e visemas da Dora

Este experimento amplia a [apresentadora neural](NEURAL-FACE.md) por opção explícita. Preserva o fluxo de energia e o recibo histórico do checkpoint 7. A análise usa o PCM final autorizado para a demonstração. A referência, o áudio, os grafos e a trilha aceita na composição estão fixados por SHA-256. A área de trabalho precisa ser confiável. O modo não aceita perfis reais.

## Decisão

A análise de energia anterior não distinguia lábios fechados de vogais com volume parecido. O novo modo usa [Wav2Vec2 fonético da Meta](https://huggingface.co/facebook/wav2vec2-lv-60-espeak-cv-ft), [exportação ONNX Community](https://huggingface.co/onnx-community/wav2vec2-lv-60-espeak-cv-ft-ONNX/tree/c69750f5043e5e1f8a71ab95dd3b98338c280c92), licença declarada Apache-2.0 em ambos. A distribuição não inclui pesos, código do provedor, motor eSpeak ou serviço remoto. Verificar avisos e termos antes de redistribuir. Modelo quantizado de 317.712.852 bytes e vocab.json com hashes em visemes.py. A revisão e os hashes permitem identificar os arquivos usados. O runtime é o mesmo ONNX Runtime 1.20.1, CPU para acústica e DirectML para rosto.

O sinal é filtrado e reduzido de 48 para 16 kHz. O classificador produz 879 posições com janela de entrada de 25 ms e avanço de 20 ms. O decodificador escolhe a classe mais provável, elimina repetições adjacentes e o branco CTC, e usa o centro de cada emissão. São âncoras estimadas, sem fronteiras fonéticas verificadas. Há divergências na pronúncia reconhecida em português, incluindo ditongos. A classe visual considera o primeiro símbolo do token. A correção explícita de /p/ em “preencho” a 7.790 ms vem do roteiro e da queda de energia entre 7.760 e 7.820 ms. A trilha separa essa origem de cada evento CTC.

As 12 formas controlam abertura, extensão lateral, arredondamento e aproximação labiodental por deslocamentos de pontos latentes. As formas vizinhas se misturam com antecipação de 15 ms. O fechamento de /p/, /b/ e /m/ tem prioridade. A energia limita a abertura em pausas. O parâmetro de contato não mede colisão física de dentes. Expressões usam o contorno de intensidade e marcações de direção específicas deste roteiro para piscadas, pequenos acenos, sobrancelhas e sorriso. O campo phonetic_lipsync indica método ativo. A qualidade exige avaliação distinta.

## Uso com os artefatos locais

Seguir o preparo de NEURAL-FACE.md, inclusive a verificação da origem e dos executáveis. Manter o grafo e vocabulário na pasta externa phones. Usar pastas novas. Se a trilha diferir da versão verificada, interromper e investigar a divergência antes de qualificar outra execução.

~~~powershell
& $r.python -B "$app/neural_face.py" face-onnx fixture.png Studio-2-Demo/speech.wav novo-host --phones phones --runtime $rt --device 1
if ($LASTEXITCODE) { throw 'Falha de inferência' }
Get-Content novo-host/presenter.json
$token = (Get-FileHash novo-host/presenter.json).Hash.ToLowerInvariant()
& $r.python -B "$app/hybrid.py" Studio-2-Demo/project.json Studio-2-Demo/studio $base novo-host nova-saida --neural-receipt $token --runtime $rt
& $r.python -B repo/tools/check_face_demo.py novo-host Studio-2-Demo/speech.wav $token $rt --baseline Neural-Host
~~~

O analisador compara o mesmo recorte facial dos vídeos a 30 fps. Mede pixels abaixo de 55 em tons de cinza na área de 64 × 36 iniciada em (228, 276). Exclui a intervenção de roteiro da média por classe. Pose, iluminação, dentes e textura podem alterar o indicador. A comparação é interna ao mesmo áudio e usa âncoras do próprio modelo. Ainda é preciso comparar contra alinhamento humano independente e avaliar continuidade perceptual e variação de falantes.
