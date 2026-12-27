# Provenance and licensing

The plugin adapts [Cutaway v0.2.0](https://github.com/half144/cutaway) under MIT, Copyright (c) 2026 half144. Preserve the full [Cutaway license](../scripts/cutaway/LICENSE). Local changes cover Chromium locale, date and empty input, validation logs and pointer seams. Product-specific API hooks were removed.

Five historical scripts (`v5_build.py`, `v5_merge.py`, `v5_review.py`, `v5_voice.py` and `v5_critical.py`) informed the [pipeline](../scripts/pipeline.py). They covered local synthesis, millisecond mapping, caption splitting, pointer drawing, two-pass loudness, full decode and sampled review. The original copies are outside the distributed skill. Their equality cannot be established from this checkout. [audit_sources.py](../scripts/audit_sources.py) reports missing, different or equal. Only two present files with matching hashes count as equal.

External dependencies, not bundled: kokoro-onnx (MIT; verify installed dist metadata), Kokoro-82M v1.0 weights (Apache-2.0 model card), ONNX model/voice-vector release model-files-v1.1, Playwright (Apache-2.0), NumPy (BSD), SoundFile (BSD), Pillow (HPND). Check transitive components including phonemizer/espeak-ng and ONNX Runtime before redistribution. Voice-vector licensing must be checked separately against release/model attribution; do not assume runtime license covers voices/training data.

https://github.com/thewh1teagle/kokoro-onnx
https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.1
https://huggingface.co/hexgrad/Kokoro-82M
https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md

The Windows installer downloads the [Gyan FFmpeg 9.0.2 essentials build](https://github.com/GyanD/codexffmpeg/releases/tag/9.0.2) with FFprobe and libx264. Check the archive's GPLv3 notice and each binary's `-version` output before redistribution. The source package excludes those binaries and the proprietary Windows Segoe UI font.
