# Registro de execução · Studio local · 20/12/2026

Base 224dfc6, branch codex/studio-v2. Aceite A00 de S02, S03, S09 e S26 como entregas documentais para a primeira etapa. A00 verificou fontes amostradas, comparou decisões com os manifestos e conferiu os registros. Primeiro parecer G01 autorizou tecnicamente o escopo isolado sob condições. Ver [revisão e hashes](G01.md). G02 não acionado pois não houve liberação. Instalação do Guardian por usuário 2.3.0, hash de tools/guardian.py igual ao arquivo de R02 d4db93d, fae632cede062f1aa167fe288450d760b0b3d7f3f862e60e5e187838de82e37a. Isso confirma só o arquivo comparado.

## Testes reproduzíveis

Na raiz Git, com STUDIO_RUNTIME apontando ao runtime.json confiável, execute os comandos abaixo. A suíte Studio pula os testes sem essa variável. Nesta rodada todos foram executados.

```powershell
python -B tools/check_inventory.py -v
python -B tests/test_distribution.py -v
python -B plugins/narrated-demo/skills/narrated-demo/scripts/test_pipeline.py -v
python -B tests/test_studio.py -v
python -B tests/test_tutorial_slides.py -v
```

A checagem de inventário passou para 25 IDs. Resultados observados 9 + 9 + 7 + 4 = **29 testes OK**. Distribuição e pipeline existentes repetidos. S18 escreveu os testes iniciais de pixels e áudio. A00 acrescentou regressão anamórfica, validação de origem, ferramentas, limites e adulteração. Clip recortado de [1,3) s, conteúdo azul depois amarelo, sobreposição branca visível só nos primeiros 60 de 120 quadros, execução duplicada. Guarda de destino existente, corte curto, WAV ±1 quadro, entrada inválida, alteração de legenda e origem incompatível rejeitados. Os quatro testes do importador usam arquivos sintéticos, incluindo mudança de hash, janela que cruza o corte e timeline obsoleta. O ensaio real abaixo é separado.

## Ambiente de voz

A v1 fixa ONNX Runtime 1.30.0. Import isolado e doctor falharam com violação de acesso local 0xC0000005. A 1.32.0 também falhou. Nenhuma causa raiz determinada. O ensaio autorizado usou wheels oficiais isoladas em pastas irmãs do checkout, pip --isolated install --no-cache-dir --no-deps --only-binary=:all: --target, hashes SHA-256 consultados no PyPI.

- [1.32.0](https://pypi.org/project/onnxruntime/1.32.0/) cp312 win_amd64 · efe7456952c243a05a53d5b8732953625144642c2f3989094277f6217f0c0c40
- [1.20.1](https://pypi.org/project/onnxruntime/1.20.1/) cp312 win_amd64 · 19c2d843eb074f385e8bbb753a40df780511061a63f9def1b216bf53860223fb

A versão mínima declarada por kokoro-onnx 0.6.1 funcionou no ensaio. MIT para ONNX Runtime, sem avaliação completa de manutenção ou exposição da versão antiga. Apenas diagnóstico com o modelo local conferido, sem redistribuição. Não promover a versão de teste para o lock. PYTHONPATH foi definido apenas nos processos de ensaio com ort120 antes do runtime anterior 1.0.0-rc.1. O Python gerenciado continua 3.12.10. O diagnóstico da v1 não exige a versão exata do ONNX, portanto conferir environment.versions no manifesto é essencial.

Com essa condição, python repo/plugins/narrated-demo/app/runtime.py doctor --runtime $rt passou. O Python do runtime executou repo/tests/self_test.py $rt e2e-ort120. Captura Cutaway e Chromium reais, validação de formulário fictício, Kokoro Dora e Alex com áudio novo, FFmpeg e FFprobe 9.0.2, duas execuções por voz, cache por hash e mtime, rejeições de modelo ausente e janela fora de duração. Os dois integration-tests.json indicam pass. Sem conta ou biometria.

## Resultados fora do checkout

Arquivo | SHA-256 | LUFS integrados | Pico dBTP
---|---|---:|---:
e2e-ort120/Dora/final.mp4 | 8e18af45ff2cc36cd921b2d758eadf7358509a1b886f4771002718e0264fa71c | −16,86 | −1,49
e2e-ort120/Alex/final.mp4 | 6f910f82be9580970ac873a562bee5c93dfd9a9210ff2c25cca7bad638096062 | −16,95 | −1,48
Studio-Dora/final.mp4 | 410dba6fcbe7213fa10a23154e76fa6ef827e644cf5f65736b9545f1baf694d7 | −16,86 | −1,49

Primeiro ensaio com áudio histórico em demo foi substituído como evidência pela produção com síntese nova. O [importador](../../plugins/narrated-demo/app/tutorial_slides.py) recebeu e2e-ort120/Dora, capture-v1/inicio.png, capture-v1/fim.png e criou studio-project. A CLI [Studio](../../plugins/narrated-demo/app/studio.py) leu studio-project/project.json e criou Studio-Dora. Manifesto final SHA-256 62b52daade2254fb2a842c393eebe556d23084d35ee732941808124d5035847e, --check aprovado. Versão anterior studio-render usada para revisão produziu MP4 idêntico, manifesto diferente. Medição independente FFmpeg loudnorm em vídeo de mesmo hash. Registro de origem 780d36163e6743d46aefd3dfd182ea74e6a1f083c350d70df3f75d6f205e568c conferido por hash na revisão final. Não identifica adulteração anterior à importação.

832 quadros, 60/1, 1920 × 1080 H.264 e AAC mono 48 kHz, 13,866667 s. Slide [0,292), captura [292,615), encerramento [615,832). SRT e VTT separados. Inspeção de A00 em seis quadros (5, 292, 490, 610, 614, 615). Abertura, formulário, digitação, confirmação e encerramento visíveis. Escuta por A00 da faixa exportada de Dora e do exemplo Alex em cópias mono 24 kHz. Frases inteligíveis e encerramentos distintos, pausa sem fala durante preenchimento. Avaliação humana, escuta no equipamento do usuário e revisão audiovisual contínua NOT_VERIFIED. A QA automática preserva esses estados.

## Decisões e próximos marcos

- M0 e M2 registrados. M1 tem 25/25 registros e decisões, 4 centrais, 8 referências, 5 opcionais, 1 serviço candidato, 4 rejeições e 3 bloqueios. Inspeção estática por amostragem, sem qualificação universal. M3 revisado para a primeira fatia. A11 e direitos dos pesos continuam parciais.
- M4, M6 e M7 parciais. Cobertura de A05 e caso de A06, preservação de A01 sob configuração experimental. Faltam cache granular v2, transições, animações, múltiplas unidades, gestão de jobs e importação de formatos além de PNG e MP4. Próximo experimento local proposto com retomada por cena, alteração de áudio, interrupção e recuperação. Verificar contenção de memória, junções, diretórios concorrentes e cancelamento antes de ampliar o escopo.
- M5 e M8 sem ensaio de clonagem, ASR ou avatar. Requerem provedores qualificados, termos dos auxiliares e referências sintéticas permitidas. Sem acesso a mídia pessoal. Não há prova de viabilidade do LongCat em 6.141 MiB. R05 mais Qwen 1.7B ultrapassa disco observado. Avaliar alternativa compacta em runtime dedicado antes de qualquer ativação.
- M9 parcial sem avatar. M10 e M11 abertos. Reproduzir ONNX em ambiente Windows independente, testar versões mantidas e requalificar instalação, reparo e rollback. G01 para as próximas mudanças de risco, G02 só em avaliação de liberação. Não houve alteração de instalador ou registro de plugin v2, publicação, merge ou push.
