# Studio 3.1.0 · retratos neurais de Dora e Alex

> Na versão 3.1.0, consulte o [guia da Fase A](MOVIMENTO-V8.md) para usar o movimento v8, o painel P01 e a montagem de capítulos.

LivePortrait é um recurso experimental opcional para GPU com CUDA. Prepare o ambiente e os pesos separadamente do [núcleo do Studio](STUDIO.md). Para narrar apenas com as vozes originais, basta o Kokoro do runtime e um projeto sem retrato.

Para animar o retrato com [voz por referência](REFERENCIAS.md), use LivePortrait com QwenClone. Com LAM, a timeline registra `qwen-acoustic-lam-v1`. A abertura e o arredondamento dependem do áudio e respeitam as pausas. A análise por fonema abaixo se aplica apenas ao Kokoro.

O [mapa Archify de movimento facial](atlas/facial.html) mostra o fluxo de animação da versão 3.1.0. Veja a [calibração v7](MOVIMENTO-V7.md), o [uso opcional do LAM](REALISMO.md) e os [ensaios longos](ENSAIOS-LONGOS.md). Os resultados abaixo preservam os limites das versões ensaiadas.

A opção de voz é independente do retrato. Dora usa pf_dora e Alex usa pm_alex com Kokoro ONNX 0.6.1, modelo v1.0 em pt-br na CPU. Mantivemos velocidade 1, trim desativado e pausas adicionais zeradas. Os roteiros usam frases breves e pontuação conversacional. [A validação](../studio/original.py) confere os perfis preservados desde a versão 2.0.0 e os hashes do modelo e do banco no recibo. Não há clonagem nesses dois perfis.

## Sincronização com as vozes originais

Em novas produções com LivePortrait e Dora ou Alex, a mesma chamada create_timed do Kokoro 0.6.1 produz a fala e a duração dos símbolos. A CLI usa a voz original e não altera a velocidade. A [conversão em visemas](../studio/visemes.py) associa os sons a nove classes de posição da boca, incluindo pausa. O projeto não precisa de novos campos. Para estes perfis a ausência de tempos interrompe a produção. QwenClone continua com controle acústico. O [verificador](../studio/neural.py) aceita versões 2 a 7 do campo neural.motion.version quando presente e confere as revisões do motor.

O campo neural.alignment recebe kokoro-visemes-v1. Nas cenas com retrato, cada entrada de cuts[].visemes contém início, fim e classe em amostras relativas ao início da fala a 48 kHz. O relógio inclui os seis quadros de folga apenas uma vez. Avaliamos o centro de cada pose de 30 Hz com antecipação de 20 ms e interpolação dos vizinhos. Nos encontros de /p/, /b/ e /m/ o alvo é a posição de repouso da foto. Prefira lábios fechados em repouso. Na v7, o controle de arredondamento desloca os pontos latentes 17 e 20 em profundidades opostas. A projeção cessa quando a mandíbula fecha. As piscadas seguem um relógio global com intervalos variáveis e semente por perfil. Os [gestos da v6](MOVIMENTO-V6.md) acompanham a intensidade da fala.

### Comparação histórica após o checkpoint 14

Os arquivos deste ensaio ficaram em ../show6/Dora e ../show6/Alex. Os comparativos em ../show6 usam o áudio novo nos dois lados. As produções precederam o ajuste na chamada do fluxo sem alinhamento e o reforço do verificador, que foi reexecutado nas quatro entregas. O protocolo sugerido por S16 compara o centro de cada evento com deslocamentos de quatro poses em cada sentido. G01 inspecionou a integração e os dados da Dora. A00 conferiu também o Alex e incorporou a exigência de 48 kHz e 60 fps, com testes negativos.

| Medida | Dora | Alex |
|---|---:|---:|
| Eventos incluindo pausas | 157 | 158 |
| Poses na RTX 4050 Laptop | 419 | 420 |
| Tempo da etapa do avatar em segundos | 60,14 | 60,88 |
| Bilabiais e vogais abertas examinadas | 9 e 17 | 9 e 16 |
| Contraste anterior em pontos percentuais | −2,65 | −1,07 |
| Contraste após alinhamento em pontos percentuais | +3,20 | +0,44 |
| Quatro poses antes e depois, em pontos percentuais | +0,82 e −1,09 | 0 e −0,23 |
| Correlação do áudio PCM decodificado | 0,9941 | 0,9933 |
| RMS da diferença em dBFS | −36,35 | −35,82 |

O contraste é a diferença entre as medianas das frações de pixels claros na boca para vogais abertas e bilabiais. O limiar é 165 em escala de cinza de 8 bits. O resultado nos dois vídeos é coerente com menor exposição dos dentes nas bilabiais. A janela é fixa, sensível à luz, à compressão e à posição. A medida é indireta e específica desses dois exemplos. O áudio regenerado difere em amostras, com textos, perfis, ativos, horários e durações preservados. A correlação não comprova identidade perceptiva. Falta avaliar outros roteiros, línguas, poses e naturalidade com ouvintes.

Para reproduzir apenas a análise com os vídeos existentes, use uma pasta vazia. O [comparador](../tools/compare_visemes.py) pressupõe exatamente os três cortes e enquadramentos destas demonstrações 1080p60.

~~~powershell
$r = Get-Content ../rt/runtime.json -Raw | ConvertFrom-Json
$dest = New-Item -ItemType Directory "../show6/qa-$(New-Guid)"
foreach ($v in 'Dora','Alex') {
    & $r.python -B tools/compare_visemes.py $r.ffmpeg "../show5/$v" "../show6/$v" $dest.FullName
    if ($LASTEXITCODE) { throw 'Comparação interrompida' }
}
~~~

Evidências locais em ../show6/qa, ../show6/tests.log (70 testes do Studio aprovados) e arquivos timeline.json, qa.json e receipt.json por vídeo. SHA-256 de final.mp4

- Dora `73970df64b2795d9a64e65fad051ec423f0359f2a9e9561fd6bfa7c71ea41d2e`
- Alex `ef4237a865a447c39624ecb5cdf5f6e3e60285c925b3e1fe95d4467e1f61d873`

## Reproduzir no laboratório

Use os roteiros de slides [Dora](../experiments/long/Dora.json) ou [Alex](../experiments/long/Alex.json). Os caminhos de runtime, permissões e ambientes são exemplos privados. Substitua-os por caminhos locais válidos. O projeto seleciona "presenter_engine": "liveportrait" na raiz e a posição em presenter por cena. Sem a chave de motor, o retrato continua no modo de relevo OpenGL. Uma falha no motor escolhido interrompe a produção.

Prepare uma [declaração privada](PRESENTER.md) válida por projeto, apenas com o bloco de foto e os vínculos exigidos aos arquivos exatos. Nestes dois projetos, omita voice e assets na declaração, pois não há clonagem nem arquivos externos nas cenas. As autorizações das demonstrações expiram. Use PNG frontal quadrado com rosto centralizado. Os pontos manuais ainda integram o contrato da foto, mas o motor neural usa a imagem inteira.

O laboratório usa PyTorch 2.8.0 cu128, NumPy 2.2.6 e PyYAML em um ambiente local confiável. A pasta de pacotes é compartilhada com o laboratório de voz, sem carregar o Qwen. Na raiz do checkout, para preparar uma cópia nova dos ativos já disponíveis, execute uma vez

~~~powershell
$r = Get-Content ../rt/runtime.json -Raw | ConvertFrom-Json
& $r.python -B tools/prepare_liveportrait.py --source ../neural5 --out ../portrait-runtime5
if ($LASTEXITCODE) { throw 'Erro no preparo' }
~~~

Para verificar a cópia existente e renderizar em um destino novo, selecione Dora ou Alex. O exemplo usa visemas sem LAM. Para o perfil atual com visemas e expressão acústica, siga a [produção com LAM](REALISMO.md).

~~~powershell
$r = Get-Content ../rt/runtime.json -Raw | ConvertFrom-Json
$v = 'Dora'
& $r.python -B -m studio.doctor --liveportrait ../portrait-runtime5
if ($LASTEXITCODE) { throw 'Ativos incompatíveis' }
$out = "../ensaio-$v-$(New-Guid)"
& $r.python -B -m studio "experiments/long/$v.json" --runtime ../rt/runtime.json --out $out --encoder h264_nvenc --grant "../permissoes/$v.json" --avatar-runtime ../portrait-runtime5 --torch-packages ../voice-lab3/venv/Lib/site-packages
if ($LASTEXITCODE) { throw 'Produção interrompida' }
& $r.python -B -m studio --verify $out
~~~

## Evidências locais após o checkpoint 11

As produções usaram ../neural5. A cópia em ../portrait-runtime5 passou pelo preparo local e pelo doctor. Cada pasta em ../show5 contém final.mp4, receipt.json, timeline.json e qa.json. Ambos os vídeos passaram pela decodificação e pela conferência dos recibos após a correção do G01.

| Medida | Dora | Alex |
|---|---:|---:|
| Quadros faciais 512 × 512 a 30 fps | 419 | 420 |
| Quadros finais 1080p60 NVENC | 836 | 839 |
| Preparação e voz em segundos | 12,125 | 14,125 |
| Etapa do avatar em segundos | 60,719 | 63,968 |
| Pico alocado pelo PyTorch em MiB | 1203,06 | 1203,06 |
| LUFS integrados | −16,59 | −16,59 |
| Pico verdadeiro em dBTP | −1,49 | −1,49 |

SHA-256 de final.mp4

- Dora `702186c00370f05517a8ba4044d35b24a36b91fa9f0bc726d9fe6f34921a2c0f`
- Alex `d3fadb64a768610ad430d06d2b75d8e629e35de366c44797b5a1592c91557d22`

A RTX 4050 Laptop executou a animação neural e a codificação. O tempo inclui processamento offline. O pico do PyTorch exclui outras alocações da placa. A cada dois quadros finais calculamos uma pose, arredondando para cima por cena. O limite naquele ensaio era de 30 segundos por cena neural e 1.800 poses na produção. Hoje são 60 segundos por cena animada e 1.800 poses por janela, com até cinco minutos no projeto. Naquele ensaio, energia e espectro da fala controlavam a boca, com piscadas e movimentos de cabeça programados. A sincronização fonética e a naturalidade percebida ainda precisam de avaliação humana. Os dois retratos são fictícios.

## Procedência e limites

O [manifesto](../studio/liveportrait.json) fixa 16 arquivos, incluindo cinco [pesos](https://huggingface.co/KwaiVGI/LivePortrait/tree/82a4fa6735ca58432b6ce39301b4b9ee066dea47) e o subconjunto usado do [LivePortrait](https://github.com/KlingAIResearch/LivePortrait/tree/9b294b3d0536135442ea73cb01e6cb3ca7029dd3). Consulte a [licença](https://github.com/KlingAIResearch/LivePortrait/blob/9b294b3d0536135442ea73cb01e6cb3ca7029dd3/LICENSE). InsightFace fica excluído. Código externo e pesos ficam fora da distribuição. O preparo com --download requer acesso externo explícito e não foi ensaiado de ponta a ponta no instalador.

O processo separado verifica hashes antes da importação e restringe a carga a pesos. Os controles Python não isolam bibliotecas nativas no sistema operacional. Permanecem pendentes a validação da cadeia de dependências em instalação limpa, a análise de redistribuição, a avaliação com mídia pessoal autorizada e a qualificação para distribuição dos ambientes e pesos de laboratório. O recibo verifica integridade e revisões conhecidas, sem autenticar a autoria ou atestar o código local exato em execução.

A suíte do Studio passou em 63 casos (../show5/tests.log). A regressão da base passou em 39 casos e nos dois fluxos curtos com retomada (../studio5-base-*.log). A revisão G01 conferiu os perfis e os hashes das entregas e apontou a falta de comparação das revisões neurais. O verificador agora rejeita divergências no código e nos pesos, com regressão em test_wrong_revision.
