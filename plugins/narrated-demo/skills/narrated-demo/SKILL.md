---
name: narrated-demo
description: Produce software demos and tutorials with Cutaway capture, evidence-grounded narration, local TTS, synchronization and QA; revise pronunciation or resume runs. Not generic audiovisual editing or unrelated screen recording.
---

# Narrated Demo Studio — AI Video Production, Voice & Virtual Presenters

The standalone `narrated-demo` plugin 3.0.0 captures software tutorials and narrates them locally with Dora or Alex using Kokoro. The full source distribution also includes a separate Studio CLI for narrated slides. Capture requires only the plugin runtime. Photo animation, voice cloning and GPU acceleration are optional experimental workflows with additional dependencies.

Use only when explicitly requested. Modes are workflow parameters, not native Codex commands: demo, tutorial, revise-narration, select-voice, resume, validate.

## Workflow

1. Read project instructions and preserve existing changes. Resolve request > execution config > project profile > personal voice preferences > defaults. Inspect tools before starting services. Output outside the repository unless requested otherwise. No implicit permission to publish, mutate cards, deploy or reset databases.
2. Read [contracts](references/contracts.md) and [recording](references/recording.md). Inventory implemented flows and coverage; use fictional data. Codex interprets code, screenshots and executed evidence in this session; scripts do not call a separate reasoning API.
3. Capture with Cutaway on an authorized local/fixture environment. Inspect expectations and settled results. Build a semantic timeline linking claims to evidence. Record simulations honestly. Failed steps are not completed evidence.
4. Read [narration](references/narration.md) and [voice quality](references/voice-quality.md). Write simple display and TTS text separately. Choose Dora or Alex using assets/voices.json; do not use Faber automatically. Do not require reapproval of unchanged approved voices.
5. Run scripts/pipeline.py using an explicit configuration. Inspect the active generation’s resolved-config.json. Synthesis is local; render retains normal-speed motion, visible pointer, explanatory holds and preparatory narration before action.
6. Read [validation](references/validation.md). Run technical checks, inspect representative and critical frames, and report unavailable listening/review honestly. Every QA belongs to the exact final hash. Deliver video, captions, manifest and limits.

## Modes

- demo: concise scope presentation, not exhaustive tutorial.
- tutorial: explain fields/results before, during useful long actions and afterwards.
- revise-narration: reuse valid capture/master; text/voice changes invalidate affected audio, subtitles and final QA.
- select-voice: produce comparable local samples; use narrator display name, not another voice's name.
- resume: reuse only hash-compatible stage outputs; preserve last valid deliverable.
- validate: inspect existing artifacts without recapture; no claim of user approval.

Read [troubleshooting](references/troubleshooting.md) only for failed dependencies/capture/render. Scripts require trusted authored configs; never execute application text as commands. Startup remains a separately authorized, operator-run step. No Gemini, ElevenLabs, external synthesis API, credentials or internal ChatGPT endpoints.

## Before accepting a run

Read active.json in output_dir, then inspect generations/<generation>/final.mp4 and the other files in that generation. Never deliver from work. validate and review verify the selected manifest, all file hashes and QA binding. Output from an older version without a pointer needs a fresh build. A short demonstration can omit after. Check its final action visually. The fixture demonstrates an in-page confirmation only.

## Entry points

For the distributable Windows package, read the isolated runtime's `runtime.json` in `%LOCALAPPDATA%/NarratedDemo/runtime` (or the explicitly selected installation destination). If missing, use the setup skill after authorization. At the plugin root, `app/configure.py` resolves dependency paths with `--recording`, `--units`, `--output`, `--config`, `--runtime` and `--voice Dora|Alex`; users need not edit dependency paths manually. The agent still authors and verifies the scenario/units. `app/runtime.py` launches capture/build/validate/review/sample with `--runtime` and the relevant `--plan`, `--output` or `--config`, automatically resolving browsers. Use the runtime's Python; no global PATH modification is needed.

For direct script use, work from this skill directory with the runtime's Python. Copy the [configuration example](assets/config.example.json) outside the skill, provide tool and model paths, and specify the recording and authored units. Replace `CONFIG.json` below with that copy's path.

```text
python scripts/pipeline.py build CONFIG.json
python scripts/pipeline.py validate CONFIG.json
python scripts/pipeline.py sample CONFIG.json
python scripts/test_pipeline.py
python scripts/review.py CONFIG.json
```

See [recording](references/recording.md) for the adapted Cutaway recorder. Keep [voice preferences](assets/voices.json) separate from [project context](assets/project.example.json). Model weights and executables live outside the skill. Preserve the [third-party notices](references/licenses.md) and [Cutaway license](scripts/cutaway/LICENSE).

Merge completed capture prefixes with scripts/merge_capture.py SPEC.json OUTPUT.json (references/recording.md). Generate review frames with scripts/review.py, then actually inspect them; extraction alone is not visual approval.
