# Ensaio local de voz por referência sintética

Este diretório documenta a experiência em laboratório. O plugin de captura 3.0.0 permanece independente de CUDA e Qwen. A instalação Desktop pode oferecer o motor opcional de clonagem. Os scripts esperam uma pasta de trabalho privada separada do Git. Não forneça arquivos de pessoas. Um WAV externo escolhido pelo usuário e qualquer texto livre ficam fora do contrato.

No Studio 3.0.0, [QwenLab](../../studio/synthetic.py) aceita somente o WAV de saída aprovado por SHA-256 para uma cena com a frase fixa. Uma nova execução pode passar nos testes de áudio deste laboratório e produzir bytes diferentes. Preserve o hash de aprovação. O [validador de referências](../../studio/intake.py) rejeita projetos QwenLab.

[QwenClone](../../studio/clone.py) segue o [fluxo de produção por referência](../../docs/REFERENCIAS.md). Use `prepare-voice` para preparar a entrada, `draft` para criar uma declaração inativa e `preflight` para conferir o projeto após a autorização. O QwenClone aceita até 24 cenas com 160 caracteres de narração por cena e processa até oito cenas por lote. Os [perfis originais de Dora e Alex](../../studio/original.py) continuam em Kokoro.

## Procedência e isolamento

- [Modelo Base 0.6B e tokenizador incorporado](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-0.6B-Base/tree/5d83992436eae1d760afd27aff78a71d676296fc), cartão Apache-2.0. Usamos apenas JSON, vocabulário, merges e os dois safetensors da revisão. Os hashes originais LFS e identificadores Git foram confrontados com os arquivos no download. [Manifesto de SHA-256](weights.json) para a execução local. Nenhum código do repositório de pesos é necessário.
- [Pacote qwen-tts 0.1.1](https://pypi.org/project/qwen-tts/0.1.1/) em wheel com SHA-256 11a290d8dabc7ef91a90c54478c8ab19b3edb1d85c0882313721892bdc4af15d. [Ambiente observado](observed.txt) é inventário de diagnóstico, não lock de distribuição. Python 3.12.10 e wheels Windows do PyTorch e torchaudio 2.8.0 cu128. Sem Gradio, interface web ou instalação global. A instalação do wheel local usou --no-deps após preparar dependências de inferência. As dependências declaradas da demonstração web não foram homologadas.
- O módulo do tokenizador 25 Hz importa [sox 1.5.0](https://pypi.org/project/sox/1.5.0/), mesmo na tarefa 12 Hz. O código do pacote procura o binário com os.popen. [Preparação local](prepare_sox.py) valida o arquivo de origem, conserva a licença BSD e substitui apenas essa descoberta por NO_SOX. Não enviar a cópia adaptada. Esse ambiente não habilita o fluxo 25 Hz.
- O lançador Windows confere o runtime Microsoft antes de iniciar o modelo. O processo de inferência usa o modo offline de Transformers e Hugging Face e rejeita subprocessos e conexões pelos eventos auditados do Python. Isso não prova isolamento de rede para todas as DLLs. Execute só em ambiente controlado com arquivos confiáveis. Não há consentimento para dados pessoais ou avaliação de identidade.

## Reprodução no laboratório existente

A pasta irmã voice-lab3 contém o ambiente virtual isolado e os insumos verificados. O script synthetic.py usa o espeakng_loader do runtime original. O teste gera uma referência de frase fixa com 5,72 s a 22.050 Hz. O script probe.py aceita apenas os bytes correspondentes ao hash dessa referência, lê a mesma memória, escolhe português, BF16 e SDPA em CUDA e gera outra frase com a transcrição da referência. O limite de 144 tokens contém a duração da resposta. A memória de pico relatada pelo alocador do Torch exclui outros processos e reservas externas.

O [ensaio](probe.py) exige CUDA disponível, `4050` no nome da GPU e mais de 3.900 MiB de memória livre na placa. O [lançador Windows](windows_probe.py) exige VCLibs Desktop verificado. Para repetir sem substituir o ensaio anterior, prepare um novo diretório privado e use os caminhos absolutos dos dois ambientes. No bloco abaixo, comece na raiz do checkout. O diretório novo recebe uma cópia local de cerca de 2,51 GB em pesos.

~~~powershell
$experimento = (Get-Item experiments/voice).FullName
$lab = (Get-Item ../voice-lab3).FullName
$rt = Get-Content ../rt/runtime.json -Raw | ConvertFrom-Json
$novo = New-Item -ItemType Directory ../ensaio-sintetico -ErrorAction Stop
Copy-Item "$lab/weights" $novo -Recurse -ErrorAction Stop
Copy-Item "$lab/sox.tar.gz" $novo -ErrorAction Stop
Push-Location $novo -ErrorAction Stop
try {
    & $rt.python -B "$experimento/synthetic.py"
    if ($LASTEXITCODE) { throw 'Falha na referência' }
    & $rt.python -B "$experimento/prepare_sox.py"
    if ($LASTEXITCODE) { throw 'Falha na preparação' }
    & "$lab/venv/Scripts/python.exe" -I -B -X faulthandler "$experimento/windows_probe.py"
    if ($LASTEXITCODE) { throw 'Falha na inferência' }
} finally { Pop-Location }
~~~

Não usar o roteiro para instalar em máquinas de terceiros. Exigir auditoria de dependências, capacidade, autorização, privacidade e qualidade antes de qualquer integração de voz pessoal. Consulte [alternativas e riscos](../../docs/research/VOICE.md).
