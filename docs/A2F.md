# M23 · Ensaio local de resposta facial

A [skill global](DESKTOP.md) também oferece `python -I -B $nd compare-claire PASTA --model CAMINHO_ONNX --out RELATORIO_NOVO` para uma saída verificada de até 30 s com visemas Kokoro suficientes. Os pesos licenciados ficam com o operador. A comparação mede respostas de duas redes e não produz vídeo.

> Este ensaio histórico compara respostas de duas redes em CPU. Na [produção do Studio](STUDIO.md), LivePortrait anima o retrato. Ao usar LAM com QwenClone, o [motor neural](../studio/neural.py) aproveita a resposta acústica sem visemas. Para preparar foto ou voz e conferir a autorização, siga o [fluxo de referências](REFERENCIAS.md). Claire fica restrito ao ensaio descrito abaixo.

## Resultado de 26 de dezembro de 2026

O [ensaio ONNX](../tools/claire_probe.py) executou de fato a rede oficial [NVIDIA Audio2Face-3D Claire 2.3.1](https://huggingface.co/nvidia/Audio2Face-3D-v2.3.1-Claire/tree/a46eafb067adfdd7cc8f5c7941586b309004561c) e o LAM convertido pela Myned AI. Foi usado ONNX Runtime 1.30.0, provedor CPU, três threads por sessão. O operador aceitou a [NVIDIA Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/) para o ensaio local. Os pesos ficam fora do repositório. O ensaio não depende do SDK completo ou de conta externa.

A [configuração oficial](https://huggingface.co/nvidia/Audio2Face-3D-v2.3.1-Claire/blob/a46eafb067adfdd7cc8f5c7941586b309004561c/network_info.json) informa janelas de 8.320 amostras a 16 kHz, deslocamento de 4.160 amostras, 16 controles implícitos e dez explícitos. Usamos emoções zeradas e um centro de janela por pose no relógio global de 30 Hz. O Claire devolveu 169 números por pose. O LAM produziu 52 controles. A trilha de áudio é extraída uma vez de cada MP4 do checkpoint 17, com o mesmo PCM de entrada para ambos os modelos, e os hashes do vídeo e PCM ficam no relatório. O preenchimento de contexto varia conforme a arquitetura.

| Projeto | Poses globais | Tempo Claire | Tempo LAM | Correlação das respostas |
|---|---:|---:|---:|---:|
| Dora | 418 | 19,09 s | 1,47 s | 0,6585 |
| Alex | 420 | 20,17 s | 1,50 s | 0,7006 |

Em cada modelo medimos a distância euclidiana ao vetor produzido por silêncio. Dividimos pelo percentil 95 da sequência e comparamos a atividade ao longo do tempo. O resultado indica covariação. Não equivale a semelhança visual, acurácia fonética, preferência humana ou medida de emoção. As arquiteturas, janelas e lotes são diferentes. As medições excluem a carga dos modelos, têm uma única repetição e coincidiram com outras tarefas na máquina. Não permitem concluir uma relação geral de desempenho. As poses globais podem diferir da soma arredondada por corte do vídeo.

O Studio manteve LivePortrait como renderizador de fotos. Uma comparação visual de Claire exigiria ainda malha, ajuste dos coeficientes, materiais e renderização 3D de identidade equivalente. O pré-voo do [comparador CSV](../tools/a2f_compare.py) não encontrou nvcc, trtexec, cmake, cl e msbuild no PATH. Esse utilitário não executa redes. O indicador de inferência dele diz respeito apenas ao próprio pré-voo.

## Reprodução na árvore de desenvolvimento

Execute os comandos a partir da raiz do checkout com o runtime local, as duas produções originais em `../show6` e o LAM em `../lam7`. Esses insumos privados ficam fora do Git. Prepare os pesos em pasta nova somente sob autorização do operador e termos aceitos. O modelo tem 159.044.772 bytes. A opção de confirmação registra uma condição já atendida. O programa não aceita termos em nome do operador.

~~~powershell
$r = Get-Content ../rt/runtime.json -Raw | ConvertFrom-Json
& $r.python -B -m tools.prepare_motion claire --source ../a2f7 --out ../claire-local --nvidia-terms-confirmed
if ($LASTEXITCODE) { throw 'Falha ao verificar Claire' }
~~~

O comando verifica uma cópia local de `../a2f7/network.onnx`. Se não houver uma cópia e o acesso externo estiver autorizado, substitua `--source ../a2f7` por `--download`. Os resultados originais estão em ../a2f7/Dora-motion.json e ../a2f7/Alex-motion.json. O utilitário limita o clipe a 30 s e exige todos os grupos fonéticos avaliados. Como o [extrator de eventos](../tools/a2f_compare.py) lê a trilha de visemas, uma produção acústica com QwenClone não fornece os eventos para este ensaio.

~~~powershell
$r = Get-Content ../rt/runtime.json -Raw | ConvertFrom-Json
$dest = New-Item -ItemType Directory "../claire-$(New-Guid)" -ErrorAction Stop
foreach ($v in 'Dora','Alex') {
    & $r.python -B -m tools.claire_probe --folder "../show6/$v" --model ../claire-local/network.onnx --lam ../lam7 --ffmpeg $r.ffmpeg --out "$dest/$v.json"
    if ($LASTEXITCODE) { throw 'Ensaio interrompido' }
}
~~~

## Comparação opcional por canal

Quando existirem duas exportações normalizadas com relógio comum, [a2f_compare.py](../tools/a2f_compare.py) aceita CSV UTF-8 com cabeçalho literal `seconds,jawOpen,mouthPucker,mouthFunnel`. O utilitário procura a amostra mais próxima do centro de cada evento em até 26 ms. O CSV sozinho não comprova que ambas as origens usaram o mesmo áudio. Confirmar os hashes do PCM e a definição dos canais antes de interpretar o resultado.

~~~powershell
python -B tools/a2f_compare.py --timeline ../show6/Dora/timeline.json --a2f ../a2f7/nvidia.csv --liveportrait ../a2f7/liveportrait.csv
~~~
