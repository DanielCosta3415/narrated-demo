# Local voice quality

The [voice profiles](../assets/voices.json) used by [pipeline.py](../scripts/pipeline.py) specify Kokoro ONNX 0.6.1, model v1.0, Dora pf_dora and Alex pm_alex, pt-br, speed1, trimFalse, sentence_pause0/clause_pause0. Zero configured pauses does not remove natural pauses. Faber is excluded from automatic choice. Profile preference approval is not full-video approval.

Model files remain external; expected SHA256 is in assets/voices.json. Inspect model/runtime versions and speaker availability; do not silently replace. Generate new comparable samples only on material profile/model change or user request. Native waveform plus processed audio duration measured, no phoneme-edge trim, crossfaded speech or header-only resampling.

Default new-run target -16 LUFS ±1LU, true peak <=-1dBTP; preserve project-approved overrides. Two-pass loudnorm then decode final AAC and measure again. STT/correlation cannot establish naturalness or pronunciation.

Subtitles: UTF-8 SRT/VTT separate; <=2 lines segmented by sense. external/selectable/burned-in/both configurable. Do not use licensed Windows fonts as redistributed assets; allow installed fallback. Confirm final legibility and reading time visually.

To compare voices, keep the same sample_text and select each profile in a separate configuration. Check the spoken name, dates, acronyms and ending in context. The sample command produces a WAV. Measure the final encoded file separately using the [delivery checks](validation.md).
