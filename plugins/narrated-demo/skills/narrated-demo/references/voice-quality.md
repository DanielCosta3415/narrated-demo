# Local voice quality

The [voice profiles](../assets/voices.json) used by [pipeline.py](../scripts/pipeline.py) pair Dora with `pf_dora` and Alex with `pm_alex`. Both use Kokoro ONNX 0.6.1 and model v1.0 with `lang=pt-br`, `speed=1`, `trim=false`, `sentence_pause=0` and `clause_pause=0`. Natural pauses may still occur. Faber is excluded from automatic choice. The recorded preference covers the sample tone and pronunciation only. Review each final video separately.

Model files remain external; expected SHA256 is in assets/voices.json. Inspect model/runtime versions and speaker availability; do not silently replace. Generate new comparable samples only on material profile/model change or user request. Native waveform plus processed audio duration measured, no phoneme-edge trim, crossfaded speech or header-only resampling.

Default new-run target -16 LUFS ±1LU, true peak <=-1dBTP; preserve project-approved overrides. Two-pass loudnorm then decode final AAC and measure again. STT/correlation cannot establish naturalness or pronunciation.

The scheduler wraps text at 43 characters, groups up to two lines per cue and divides the window in proportion to cue length. Rewrite any word that leaves a line over the limit. Check meaning across line breaks, legibility and reading time visually. Keep separate UTF-8 SRT/VTT files and choose the configured subtitle mode (external, selectable, burned-in or both). Use installed fonts without redistributing licensed Windows font files.

To compare voices, keep the same sample_text and select each profile in a separate configuration. Check the spoken name, dates, acronyms and ending in context. The sample command produces a WAV. Measure the final encoded file separately using the [delivery checks](validation.md).
