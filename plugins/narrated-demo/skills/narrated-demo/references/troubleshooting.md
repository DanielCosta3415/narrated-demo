# Recovery

Identify the runtime first. At the plugin root run `python app/runtime.py doctor --runtime RUNTIME_JSON` with the selected runtime's Python and the matching JSON path. Keep the diagnostic with that installation. See [setup](../../setup/SKILL.md) before repairing or rolling back.

- Missing tool/model: inspect doctor output; provide explicit paths or install external dependency in dedicated runtime. No downloading binaries/models into skill package.
- espeak/ONNX DLL denied by sandbox: request appropriate execution approval; do not switch voice/engine silently.
- Wrong validation language: full Chromium channel + configured locale/--lang; capture validationMessage evidence.
- Ambiguous selector: exact unique selector; preserve partial timeline, resume from completed boundary and verified fixture state.
- For timestamp stutter, retain millisecond PNG durations, use `option framerate 1000` in the concat file and restore Cutaway slowdown once only.
- Cache mismatch: dependent stage signature changes; retain old artifact, create replacement atomically. Never trust presence alone.
- Font missing: configured installed fallback; no Windows font redistribution.
- Cadence violation/decode failure: do not deliver as passed; preserve valid prior video and report precise stage.

## Which files should I keep after a failure?

- EEXIST under recording/frames means the recorder found an existing folder. Use a new output path and keep the old capture intact.
- If the last action disappears, inspect lead, visual_duration and duration in timeline.json. Compare decoded_bounds with the intended timing and inspect the final frame.
- If a render fails, do not pair the remaining video with newly written captions. Compare the previous manifest and QA with the retained delivery. Follow [validation](validation.md) before reuse.

If review reports a mismatch, preserve the entire generation, inspect active.json, and rebuild from trusted inputs. Do not edit the recorded hashes. A native import failure needs a working Microsoft Visual C++ x64 environment. Run doctor with the installed Python and check the reported runtime.
