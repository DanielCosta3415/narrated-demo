# Capture and evidence

Cutaway v0.2.0 sources are vendored with MIT notice. Adapted capture preserves full Chromium channel, configurable locale, initial pointer seam, empty/date input handling and validationMessage logs. Product-specific API fixtures are not bundled. Do not put tokens/storage states in manifests.

The Windows plugin's `doctor` checks Node 24.11.0, Playwright 1.63.0 and the full Chromium executable under revision 1243. Keep binaries in the dedicated runtime. For direct invocation from the skill directory, use the configured Node executable and set `PLAYWRIGHT_BROWSERS_PATH` to the runtime's browser directory.

```text
node scripts/capture.mjs PLAN.json OUTPUT_DIRECTORY NODE_RUNTIME_DIRECTORY pt-BR
```

NODE_RUNTIME_DIRECTORY must have package.json and resolvable playwright. Wrapper dynamically loads the vendored recorder; no invented Cutaway CLI flags. Plan is actual Cutaway plan schema; inspect scripts/cutaway/plan.mjs when constructing it. Standard click/type/scroll/wait/focus/press and expectations are available. No product startup or fixture API action is executed by the wrapper.

Inspect native validationMessage language before major capture. Use isolated generic HTML fixtures first. Confirm persisted outcomes beyond a visible success toast. Record simulated failures and real fixture concurrency distinctly. Storage state, authenticated capture and fixture mutation require explicit scoped operator handling, not config commands.

Recover partial capture by selecting completed steps only, retaining source hashes and seam state. Join monotonic timelines with explicit offsets, normalized slow-motion and file references. Do not reuse a segment after relevant product/data changes without validating its evidence.

Merge spec: schema_version 1, segments array of objects with timeline path and optional completed_steps prefix count. scripts/merge_capture.py rejects incomplete prefixes and mismatched viewport/scale; the operator must verify state continuity and initial pointer seams. Install browser outside sandbox if required by permission policy; PLAYWRIGHT_BROWSERS_PATH can point to an existing authorized browser installation.

Pointer mapping: CSS position / viewport -> encoded source pixels -> aspect-preserving fit/pad -> output. Overlay arrow/I-beam and click halo, check bounds. Distinguish browser screencast cadence from final CFR encoding and reconstructed pointer cadence.

## What should stay private?

Use fictional inputs. Check the plan, typed values, upload paths, validation messages and captured frames before sharing. Keep the raw capture in a restricted directory when preparing public media.

## What does the bundled page prove?

The [fixture](../assets/fixture.html) runs locally. Step 0 submits an empty required field. Check validationMessages for an actual message. Step 1 types “Pedido fictício” into #description. Step 2 clicks #save and expects “Pedido fictício salvo: Pedido fictício” in #result. This is a DOM change. Persistence requires separate evidence from the target system.

Use a fresh capture directory. Start with a desktop viewport and pointer trace. This plugin rejects device settings and mobile gestures. Use an absolute HTTP, HTTPS or file URL. The plan loader also resolves `file:./` URLs relative to the plan directory. Only an `upload` step takes a `file` field. Supply one regular file or a nonempty list of regular files. Relative paths resolve from the plan directory and are checked before the browser opens.

The self-test checks expectValidation against #description and an empty #result before typing. Keep the capture timeline separate from the composed timeline described in [contracts](contracts.md).
