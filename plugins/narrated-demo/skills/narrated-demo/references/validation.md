# Validation and delivery

Start from `active.json` in the configured output directory and select one generation. Check its [delivery contract](contracts.md) before comparing the video with the recording. A successful self-test establishes evidence for the fictional page and the generated files only.

Validate metadata AND entire decode; inspect decoded-frame PTS, not r_frame_rate alone. Compare planned timing/audio duration and final duration; preserve ending, never -shortest a voice track. Validate speech/subtitle windows and pointer bounds. QA stores the MP4 SHA256, configuration and timeline signatures, UTC timestamp and output path.

Inspect each settled unit and critical states/validation/scroll/cursor/first-last frames. Use continuous audiovisual review and actual listening only when supported; otherwise not_verified. Silent or duplicate frames may be deliberate holds; review map before labelling freezing. No unsupported probability scores.

Deliver MP4, SRT/VTT, timeline, manifest, QA and coverage. State mock scope, blocked/unimplemented integrations, sampled versus integral review and user approval state. Changed speech requires new audio/subtitle/final checks even if visuals reused.

Test scripts/test_pipeline.py plus a short fixture capture, local voice and render/decode. Tests do not authorize opening product services. Metadata validator is additional, not end-to-end proof. If discovery isn't visible, retry in a new chat/restart; don't claim a successful selector observation without evidence.

## What remains manual after technical success?

For each unit, `review` extracts a preparation frame and a result frame. Inspect the actual first and last frames separately. In `review/<id>/samples.json`, match `video_sha256` to the delivered MP4 and each sample hash to its PNG. Extraction leaves the review status at `not_verified`. Record inspection and listening results separately.

Check the audio through the last spoken syllable. validate verifies file hashes and the timeline signature, decodes each track, checks audio continuity and timing, and requires every speech interval within decoded audio. The audio boundary allowance is one AAC frame (1024 samples) plus rounding tolerance. review verifies the selected generation before extracting frames. Both commands reject a changed SRT. Preserve a clean delivery before another build.
