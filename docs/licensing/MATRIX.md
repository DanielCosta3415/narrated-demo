# Matriz de licenças e dependências

A indicação do GitHub e os avisos vinculados orientam triagem. Nenhuma nova autorização de redistribuição é inferida. Ver [avaliação dos modelos](../models/AI.md).

ID | Código | Pesos e auxiliares | Disposição
---|---|---|---
R01 | [MIT](https://github.com/DanielCosta3415/narrated-demo/blob/224dfc6d3d0387213ebd8b486c728681b5411dbe/LICENSE) | NOT_VERIFIED | CORE_INTEGRATION
R02 | [MIT](https://github.com/DanielCosta3415/fullstack-guardian/blob/d4db93d0fd7c468a9d7465a740183c452b95930c/LICENSE) | NOT_APPLICABLE | REFERENCE_IMPLEMENTATION
R03 | [MIT](https://github.com/browser-use/video-use/blob/43cfc566833548093455c9d4a46bd69913b7e552/LICENSE) | NOT_APPLICABLE | REFERENCE_IMPLEMENTATION
R04 | [MIT](https://github.com/SafeMantella/local-video-use/blob/b9d38e8a8e97b239a8274bbb589f3954f3807f2d/LICENSE) | Serviço ou extra opcional NOT_VERIFIED | REFERENCE_IMPLEMENTATION
R05 | [AGPL-3.0](https://github.com/debpalash/VoiceStudio/blob/9a4bdeb85c02bdc60c7f1378c03da728a2177d3e/LICENSE) | NOT_VERIFIED | LOCAL_SERVICE
R06 | [Apache-2.0](https://github.com/QwenLM/Qwen3-TTS/blob/022e286b98fbec7e1e916cb940cdf532cd9f488e/LICENSE) | Base ver AI.md, redistribuição NOT_VERIFIED | OPTIONAL_PROVIDER
R07 | [MIT](https://github.com/meituan-longcat/LongCat-Video/blob/58eb336edc5c8c63389838727e40b8c18434e54e/LICENSE) | Avatar 1.6 ver AI.md, auxiliares NOT_VERIFIED | BLOCKED
R08 | [MIT](https://github.com/michael-borck/slide-stream/blob/e3b6c3ae9044f925838a87ae16be8a4a230cc577/LICENSE) | Serviço ou extra opcional NOT_VERIFIED | REFERENCE_IMPLEMENTATION
R09 | [GPL-3.0](https://github.com/Comfy-Org/ComfyUI/blob/3c786618c44d24ee483cc5a5ca9f943e10a8ee3a/LICENSE) | NOT_VERIFIED | REFERENCE_IMPLEMENTATION
R10 | [Apache-2.0](https://github.com/MeiGen-AI/InfiniteTalk/blob/50aa0a94184315407a991ae804d9b58d6d311ba8/LICENSE.txt) | NOT_VERIFIED | BLOCKED
R11 | [Apache-2.0](https://github.com/OpenBMB/VoxCPM/blob/300e4260b509066151d623dc9c0aa922cf82232b/LICENSE) | NOT_VERIFIED | OPTIONAL_PROVIDER
R12 | [MIT](https://github.com/thewh1teagle/kokoro-onnx/blob/41d70e032546ff4de48603a2ce2cbc95983baa76/LICENSE) | [Kokoro Apache-2.0](https://huggingface.co/hexgrad/Kokoro-82M), vetores separados | CORE_INTEGRATION
R13 | [MIT](https://github.com/devhalf2/cutaway/blob/89b3f855d8793695e914fa734834ea0d5b25b21d/LICENSE) | NOT_APPLICABLE | CORE_INTEGRATION
R14 | [LGPL/GPL conforme build, v1 Gyan GPLv3](https://github.com/FFmpeg/FFmpeg/blob/f2651a27608601d1787168dadfcf64f841897c66/LICENSE.md) | NOT_APPLICABLE | CORE_INTEGRATION
R15 | [Remotion License](https://github.com/remotion-dev/remotion/blob/f7bf0e882db6f7b06e0069bb418c6792f1ec2473/LICENSE.md) | NOT_APPLICABLE | REJECTED_WITH_REASON
R16 | [MIT](https://github.com/ManimCommunity/manim/blob/637c86fd63af247eee6adde55fb9280a8e2ac422/LICENSE) | NOT_APPLICABLE | OPTIONAL_PROVIDER
R17 | [Apache-2.0](https://github.com/heygen-com/hyperframes/blob/1bdf01f41ccef250a623749bc37160789a627c18/LICENSE) | NOT_APPLICABLE | OPTIONAL_PROVIDER
R18 | [MIT](https://github.com/jamiepine/voicebox/blob/3448b18eb769349bf64a1e54737aa368a1446678/LICENSE) | NOT_VERIFIED | REFERENCE_IMPLEMENTATION
R19 | [Apache-2.0](https://github.com/antgroup/echomimic_v3/blob/7e89489ca51c0d008fc1963ec6c03fc5bd0b9397/LICENSE.txt) | NOT_VERIFIED | BLOCKED
R20 | [Apache-2.0 com exceções](https://github.com/OpenTalker/SadTalker/blob/cd4c0465ae0b54a6f85af57f5c65fec9fe23e7f8/LICENSE) | NOT_VERIFIED | OPTIONAL_PROVIDER
R21 | [MIT](https://github.com/resemble-ai/chatterbox/blob/ab55923c27757c90cfcc407baa57dc25a7d25217/LICENSE) | NOT_VERIFIED | REFERENCE_IMPLEMENTATION
R22 | [GPL-3.0](https://github.com/brentlaster/ai-avatar-studio/blob/ca324abd3b4175773bc529c8e1605abdc350ebc5/LICENSE) | NOT_VERIFIED | REJECTED_WITH_REASON
R23 | [MIT](https://github.com/PunithVT/ai-avatar-system/blob/b1d2ac22d4370a19077d65fa3136555d114c18eb/LICENSE) | NOT_VERIFIED | REFERENCE_IMPLEMENTATION
R24 | [DUIX Community](https://github.com/duixcom/Duix-Avatar/blob/1328feb5871448c8fa3d0e45b3bbc87e7c1d458a/LICENSE) | NOT_VERIFIED | REJECTED_WITH_REASON
R25 | [MIT](https://github.com/ollama/ollama/blob/8a71c43b48a2f3adc89651b62d0ee95060f08cea/LICENSE) | NOT_VERIFIED | REJECTED_WITH_REASON

## SBOM parcial da v1

Dependências resolvidas nos locks do plugin. Não cobre binários internos, codecs vinculados ou toda a cadeia dos provedores descartados. Python, Chromium e downloads geridos por uv e Playwright exigem controle separado. Preservar LICENSE de Cutaway, não redistribuir Segoe UI, vozes, pesos ou executáveis sem revisar termos. Ver [FFmpeg](https://ffmpeg.org/legal.html) e [avisos](../../THIRD_PARTY.md).

- PyPI attrs==26.1.0
- PyPI cffi==2.1.1
- PyPI cloudpickle==3.1.2
- PyPI dlinfo==2.0.0
- PyPI espeakng-loader==0.2.4
- PyPI flatbuffers==25.12.19
- PyPI joblib==1.6.0
- PyPI kokoro-onnx==0.6.1
- PyPI numpy==2.5.3
- PyPI onnxruntime==1.30.0
- PyPI packaging==26.3
- PyPI phonemizer==3.4.0
- PyPI pillow==12.3.0
- PyPI protobuf==7.36.2
- PyPI pycparser==3.0
- PyPI soundfile==0.14.0
- PyPI typing-extensions==4.16.0
- npm node_modules/playwright 1.63.0
- npm node_modules/playwright-core 1.63.0
