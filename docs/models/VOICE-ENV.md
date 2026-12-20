# Ambiente experimental de voz · Windows x64

Inventário observado no processo CPU CPython 3.12.10. Serve para diagnóstico e comparação, sem aprovação de redistribuição. Não contém URLs privadas ou pesos. O processo usou um venv separado e o diretório ort120 à frente dos pacotes pelo PYTHONPATH do processo. O pacote ONNX Runtime é o mesmo ensaio de [M0](../testing/RESULTS.md). Não adotar este inventário como lock de instalação. Faltam hashes e qualificação de toda a cadeia Python.

```text
accelerate==1.12.0
certifi==2026.11.20
cffi==2.1.1
charset-normalizer==3.5.3
cloudpickle==3.1.3
colorama==0.4.6
coloredlogs==15.0.1
decorator==5.3.2
einops==0.8.2
filelock==4.7.0
flatbuffers==26.12.11
fsspec==2026.9.0
huggingface_hub==0.36.2
humanfriendly==10.1
idna==3.22
Jinja2==3.1.6
joblib==1.6.0
lazy-loader==0.6
librosa==1.0.1
llvmlite==0.50.0
MarkupSafe==3.0.4
mpmath==1.3.0
msgpack==1.2.4
narwhals==2.31.0
networkx==3.7
numba==0.68.1
numpy==2.3.5
onnxruntime==1.20.1
packaging==26.4
pip==25.0.1
platformdirs==4.16.0
pooch==1.9.0
protobuf==7.37.1
psutil==7.2.2
pycparser==3.12
pyreadline3==3.6.1
PyYAML==6.0.5
qwen-tts==0.1.1
regex==2026.12.19
requests==2.34.2
safetensors==0.8.0
scikit-learn==1.10.0
scipy==1.18.1
setuptools==80.10.2
soundfile==0.14.0
sox==1.5.0
soxr==1.2.0
sympy==1.14.0
threadpoolctl==3.8.0
tokenizers==0.22.2
torch==2.8.0
torchaudio==2.8.0
tqdm==4.70.2
transformers==4.57.3
typing_extensions==4.16.0
urllib3==2.8.1
```

pip check apontou Gradio ausente para qwen-tts. A interface web ficou desabilitada. O wrapper SoX 1.5.0 avisou que o executável de sistema não está disponível. O caminho 12 Hz com áudio em memória não exigiu esse programa. Sem FlashAttention. Não extrapolar para outros tokenizadores ou aceleração CUDA.

| Pacote ou modelo | Procedência observada | Decisão |
|---|---|---|
| Qwen3-TTS Base 0.6B + tokenizador de fala | [Cartão e árvore](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-0.6B-Base/tree/5d83992436eae1d760afd27aff78a71d676296fc), Apache-2.0, [hashes](../../plugins/narrated-demo/app/voice_model.json) | Experimento de referência sintética, sem redistribuir pesos |
| qwen-tts | [Código analisado](https://github.com/QwenLM/Qwen3-TTS/tree/022e286b98fbec7e1e916cb940cdf532cd9f488e), Apache-2.0, [pacote](https://pypi.org/project/qwen-tts/0.1.1/) | Interface Python direta sem servidor. Paridade byte a byte do wheel com o Git não verificada |
| Whisper Base | [Modelo oficial](https://huggingface.co/openai/whisper-base/tree/e37978b90ca9030d5170a5c07aadb050351a65bb), Apache-2.0 no cartão, [hashes](../../plugins/narrated-demo/app/voice_asr_model.json) | Rascunho local em português. Não substituir legendas ou fundamentação por ASR |
| Referências de fala | Masters sintéticos do teste Kokoro v1 descrito em [RESULTS](../testing/RESULTS.md) | Somente ensaio interno, sem afirmar licença comercial de vozes ou autorização de identidades humanas |

A coleta foi limitada aos arquivos listados nos dois manifestos, com conferência contra os identificadores da revisão do provedor e SHA-256 dos pesos safetensors. Não usar scripts remotos ou download automático. O aplicativo verifica os arquivos em pastas dedicadas. Comparar também os manifestos com uma revisão confiável do produto. Um hash registra integridade e não autentica titularidade.
