# Plugin data contracts

The plugin version and its file formats evolve independently. Use the version field in the file you are reading.

| Files | Expected field | Value |
|---|---|---|
| Configuration, units, output timeline, `active.json`, cache entries and QA | `schema_version` | 1 |
| Delivery manifest | `schema_version` | 2 |
| Cutaway v0.2.0 capture timeline | `version` | 1 |

The pipeline rebuilds unversioned cache entries. Preserve the original capture format when adapting input.

Config: assets/config.example.json; paths relative to configuration file. Executables are explicit paths or PATH names, never shell strings. No credentials or arbitrary startup hooks. Resolved configuration and hashes are persisted per run. Mode enum: demo/tutorial/revise-narration/select-voice/resume/validate.

Units: assets/units.example.json. Unique id, chapter, title, nonempty ordered step indexes. before/during/after each has text_display and text_tts. Optional phases may be empty in demo. Tutorial requires before and after; useful long-action commentary is authored, not generic filler. Every unit has grounding entries: claim, status (confirmed/supported_with_limits/unverified), evidence. Never narrate an unverified claim as fact.

Coverage statuses: demonstrated, blocked, not_implemented, out_of_scope, not_applicable. demonstrated references valid unit IDs. Record missing flows; do not fabricate completeness.

Capture: frames with t/file; pointer points t/x/y in CSS pixels; clicks; cursors; steps start/expectationEnd; viewport width/height; capture scale; duration and complete status. External version checked. All times in seconds without early rounding; FFmpeg concat timebase 1ms. No frame duplication claim as native compositor 60fps.

Output timeline contains parts, source spans, holds, global speech/caption windows and total duration. Before speech must finish before motion starts. Speech/captions ordered and nonoverlapping. Time mapping normalizes explicit Cutaway slowdown only; not arbitrary speed-up.

manifest.json records environment, resolved profile, configuration, input hashes for recording, units, model and voices, pipeline hash, final MP4 hash, coverage and status. stages lists the active cache signatures and digests. artifacts binds the MP4, QA, timeline, resolved configuration and SRT, VTT and ASS files. active.json binds the manifest digest and generation ID. Consumers must resolve the pointer once and verify the selected generation. Cache hit requires input signature AND output hash. Model/voice/text => audio; capture => source; pacing/text => composition; subtitles/output => final QA. A changed final file invalidates all prior whole-file QA.

QA status enum: pass/fail/not_verified. Categories: technical integrity, visual sampling, continuous audiovisual review, perceptual listening, user approval. Technical success never upgrades other categories. Reuse visual review only with identical visual-clips/layout hashes and disclose reuse.

## Which file belongs to which step?

| File | Producer | Consumer |
|---|---|---|
| recording/timeline.json and frames | capture.mjs | pipeline.capture reads the Cutaway version, complete status and PNG paths |
| units.json | Author | pipeline.units checks ordered step indices, phases and grounding fields |
| config.json | configure.py or author | pipeline.load_config resolves paths relative to the config |
| timeline.json and captions | pipeline.schedule | render, validate and review use the scheduled timeline |
| final.mp4 and qa.json | render and validate | Reviewer checks the video hash, configuration and schedule |
| manifest.json | Successful build | Delivery owner checks inputs and final hash |

Use zero-based steps. The [example units](../assets/units.example.json) cover only the first click of the self-test. For the entire example, use steps [0, 1, 2] and author the typing and confirmation as in app/self_test.py. Confirm the expectation in your recording before changing grounding to confirmed or marking coverage demonstrated. Configuration mode and command are separate. Use build for tutorial, demo, resume or revise-narration, sample for voice comparison, and validate for existing output. Tutorial mode requires both display text and speech after trimming whitespace for before and after. Verify that both express the same meaning.

Every unit needs all three phase objects, including both string fields. For an unused optional phase, set both strings to `""`. The scheduler skips phases with empty `text_tts`, even if `text_display` has content. At least one phase must have speech in every unit. The visual span runs from the first selected step's `start` through the last step's `expectationEnd`. Selecting steps [0, 2] still shows the intervening action.

Run `validate` and `review` with the original resolved configuration. Changing the configuration's `mode` to `validate` after a tutorial build changes its signature.

## Storage and migration

Build locks output_dir/build.lock, reuses intermediates in work and copies the finished set to generations/<id>. The pointer changes only after verification. The old layout stays untouched. Retain your original capture and units, then build a new generation before validate or review. Review samples are separate in review/<id>. Sample WAVs are in samples/audio. Inputs and intermediate paths are provenance, not portable media dependencies.
