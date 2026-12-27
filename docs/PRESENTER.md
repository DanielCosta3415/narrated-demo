# Studio 3.1.0 · voz por referência e retrato animado

> Na versão 3.1.0, consulte o [guia da Fase A](MOVIMENTO-V8.md) para usar o movimento v8, o painel P01 e a montagem de capítulos.

O [fluxo de preparação](REFERENCIAS.md) gera o PNG, as coordenadas do rosto, o WAV mono e uma declaração inativa, sem conceder permissões. Estes comandos descrevem a CLI de baixo nível.

Consulte os mapas Archify de [autorização](atlas/consentimento.html) e [voz](atlas/voz.html). A [calibração v7](MOVIMENTO-V7.md) foi medida com LivePortrait e as vozes originais de Dora e Alex.

O contrato abaixo descreve o modo padrão de relevo. Para presenter_engine igual a liveportrait, consulte os [parâmetros do motor neural](NEURAL.md), inclusive o novo significado de --avatar-runtime.

O [exemplo](../studio/presenter.json) usa três cenas e uma referência sintética. O plugin e o Studio compartilham a versão 3.1.0. Clonagem com QwenClone, retrato em relevo e LivePortrait são opcionais e experimentais. Instale os ambientes de voz e imagem separadamente do núcleo Kokoro. O exemplo usa QwenClone em GPU e relevo com OpenGL.

## Contrato da CLI

| Entrada | Comportamento |
|---|---|
| voice igual a QwenClone | Uma transcrição e uma referência autorizada por produção. Até 24 cenas em lotes de oito, com até 160 caracteres por fala, áudio gerado em português a 24 kHz. Sem reutilização de WAV, cache persistente de identidade ou voz substituta |
| presenter em cena | panel reserva o lado direito do slide. top-left, top-right, bottom-left ou bottom-right colocam o retrato em um canto. Omitir desativa nessa cena. Incompatível com overlay na mesma cena |
| --grant | Caminho explícito para a declaração privada do operador. O projeto não escolhe a autorização. Usar somente os blocos correspondentes aos recursos ativos |
| --voice-lab | Ambiente local Qwen confiável preparado conforme o [laboratório](../experiments/voice/README.md). Obrigatório apenas com QwenClone |
| --avatar-runtime | Pasta de módulos ModernGL 5.12.0 e glcontext 3.0.0 para CPython 3.12 Windows x64. Obrigatória somente com presenter. O verificador compara os módulos com [hashes locais](../studio/graphics.json) |

A captura de exemplo é o master sem legendas de uma execução com formulário fictício. Cada produção deve usar uma nova pasta de destino. Execute da raiz da árvore de trabalho. Substitua os caminhos privados abaixo. Copie o JSON de exemplo para uma pasta com o MP4 correspondente, prepare o arquivo de autorização em outra pasta e use ambientes já provisionados.

~~~powershell
$runtime = (Get-Item ../rt/runtime.json).FullName
$rt = Get-Content $runtime -Raw | ConvertFrom-Json
& $rt.python plugins/narrated-demo/app/runtime.py doctor --runtime $runtime
if ($LASTEXITCODE) { throw 'Verifique o runtime de mídia' }
& $rt.python -B -m studio.doctor --voice-lab ../voice-lab3 --avatar-runtime ../avatar-lab4/packages
if ($LASTEXITCODE) { throw 'Verifique os módulos do Studio' }
& $rt.python -B -m studio ../show4/project.json --runtime $runtime --out ../show4/nova-saida --encoder h264_nvenc --grant ../rights4/grant.json --voice-lab ../voice-lab3 --avatar-runtime ../avatar-lab4/packages
if ($LASTEXITCODE) { throw 'Entrega interrompida' }
& $rt.python -B -m studio --verify ../show4/nova-saida
~~~

O ensaio usou três horas de validade. O [validador](../studio/consent.py) exige expires_at futuro, em ISO 8601 com fuso explícito, conforme o relógio local. Uma autorização vencida bloqueia uma nova execução. A verificação dos arquivos já produzidos continua disponível. Para validar uma entrega prévia use --verify ../show4/studio. O parâmetro --preview reduz o tamanho do vídeo para 960×540 e ainda gera fala e retrato. O modelo experimental QwenLab continua aceitando somente seu vetor original fixo.

## Autorização e privacidade

A declaração em UTF-8 tem limite de 16.384 bytes. Inclua voice apenas para QwenClone e photo apenas quando houver presenter. O uso conjunto exige ambos. O fluxo protegido recusa --keep-speech, --reuse e --synthetic-probe. A declaração deve ficar em pasta privada fora do projeto de mídia, com as referências como arquivos locais vizinhos. O exemplo abaixo é intencionalmente inativo. Somente o operador com autorização para as referências, o roteiro, o contexto e a finalidade pode declarar o uso. Não grave amostras, permissões ou pesos no Git.

~~~json
{
  "schema_version": 1,
  "purpose": "local-studio-render",
  "authorized": false,
  "revoked": true,
  "expires_at": "2000-01-01T00:00:00Z",
  "project_sha256": "SHA256 do arquivo JSON exato",
  "assets": {"demo.mp4": "SHA256 do MP4"},
  "voice": {
    "file": "reference.wav",
    "sha256": "SHA256 do WAV",
    "transcript": "Transcrição exata da fala de referência."
  },
  "photo": {
    "file": "portrait.png",
    "sha256": "SHA256 do PNG",
    "mouth": [631, 766, 175],
    "eyes": [521, 537, 733, 537]
  }
}
~~~

Use Get-FileHash -Algorithm SHA256 para conferir arquivos. O JSON identifica os nomes e os hashes de todas as entradas externas das cenas em assets. Omita assets se não houver entradas externas. Um arquivo alterado exige nova conferência. A transcrição deve ter conteúdo e até 500 caracteres imprimíveis. A referência de áudio deve ser WAV PCM16 mono de até 2.000.000 bytes, com 3 a 15 segundos e taxa de 16 a 48 kHz. A foto deve ser PNG de quadro único, até 16 MiB, quadrada RGB ou RGBA de 256 a 2048 pixels, frontal, com lábios fechados e luz uniforme. Os nomes das referências aceitam de 1 a 72 letras ASCII, dígitos, hífens ou sublinhados antes de .wav ou .png. As coordenadas inteiras positivas começam no canto superior esquerdo. mouth contém x e y da junção dos lábios e largura da boca. eyes contém os dois centros oculares em ordem da esquerda para a direita na imagem. As coordenadas do exemplo correspondem exclusivamente ao retrato fictício de 1254 pixels da demonstração.

O processo revisa o escopo antes de inferir voz, antes da animação e antes de promover o diretório temporário. Para retirar o consentimento marque revoked como verdadeiro. LivePortrait também verifica a permissão antes de cada janela CUDA. Para interromper a execução em curso, use Ctrl+C. A revogação não apaga arquivos já entregues. Intermediários ficam em pasta temporária no volume de destino e são removidos no encerramento normal. Uma falha abrupta pode deixar arquivos residuais. A entrega contém fala, rosto, texto, hashes e perfil técnico. Mantenha acesso restrito à pasta inteira.

A declaração registra a decisão do operador. Não há assinatura de terceiro nem comprovação de titularidade. Os diretórios do runtime, laboratório, autorizações e saída devem ser locais, confiáveis e protegidos contra alteração. Os controles Python de rede e subprocessos não comprovam isolamento das bibliotecas nativas. A cadeia completa das dependências ainda não foi homologada. Para reproduzir estes ensaios, use somente referências sintéticas.

## Processo de produção

1. O worker de voz usa Microsoft VCLibs verificado, um processo CPython isolado, pesos fixados e referências transmitidas em memória. Os textos compartilham uma representação da voz por lote. O processo termina antes do render. Prazo de 600 segundos por lote de voz, sem nova tentativa automática.
2. A timeline mede a fala, reamostra para PCM mono de 48 kHz e insere as margens. A animação lê os mesmos intervalos do áudio mestre antes da compressão e normalização. São 800 amostras por quadro da saída. Cada pose de 30 Hz usa 1600 amostras. A última janela recebe zeros quando a cena tem número ímpar de quadros.
3. Uma malha paramétrica em relevo divide o retrato na linha dos lábios. A mandíbula gira, os lábios se separam e a cabeça acompanha movimentos discretos. Energia e bandas de frequência determinam abertura e arredondamento. O relevo fecha a boca durante o silêncio, suaviza o arredondamento e varia a duração das piscadas ao longo do vídeo. O método aproxima formas e profundidade a partir das marcações. Não reconstrói a anatomia individual, identifica fonemas ou sintetiza mãos e corpo.
4. OpenGL produz 640×640 a 30 fps por até 30 segundos por cena com apresentador. O RGB temporário ocupa aproximadamente 1,1 GB para 30 segundos. FFmpeg gera o clipe mudo e o encaixa na composição a 60 fps. O encoder escolhido é explícito. A validação final decodifica vídeo e AAC, verifica continuidade, volume e integridade.

## Instalação e retorno

O ensaio usou uv pip install com --only-binary :all: e --target apontando para um diretório novo fora da instalação da v2. Os dois pacotes gráficos usam MIT segundo os metadados instalados. O diagnóstico verifica os arquivos esperados e compila os shaders. Confira as licenças e hashes ao trocar plataforma ou versão. Não autorize pacotes fornecidos pelo projeto de mídia. Para usar o núcleo sem esses ambientes, escolha Alex ou Dora e remova os campos de retrato e as opções de laboratório. O instalador do plugin não provisiona QwenClone, OpenGL ou LivePortrait. Reparo e atualização automática dos dois ambientes experimentais permanecem pendentes.
