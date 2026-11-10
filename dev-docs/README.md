# TWL Development Documentation

This directory contains TWL-specific planning, research, decisions, and upstream proposal drafts for the CGlide fork.

These documents belong on `TWL-ComfyUI-CGlide-Dev`. They are not part of the upstream project and must not be included in branches used for upstream pull requests.

## Current handoff - 2026-11-10: v1.5.0 installed and synchronized

### Encoding compatibility follow-up - 2026-11-10

The user's first regular-workflow run reached Glide Video but failed with `av1_nvenc: No capable devices found` on an RTX 3090. The upstream examples selected AV1 GPU encoding and stored an empty fallback widget value; the actual failed API prompt confirmed `fallback_on_failure: false`. This was an encoder/defaults issue, not a model-generation failure. Both examples now explicitly use `H.264 (compatible)`, `fallback_on_failure = true`, and `quality = high`. Dev workflow fix: `f876832`; installed core and `integration/twl-upstream-v1.5.0`: `1b99135`. Backend/companion code is unchanged. Current open workflows retain their own settings: change Glide Video node 149 to H.264 (compatible) and enable fallback; no restart is needed for those widget changes. We did not modify the open graph, queue work, restart ComfyUI, or delete real media.

Verification: the real Glide Video function encoded four generated 64x64 frames to an H.264 High/yuv420p MP4 using the installed ffmpeg in a temporary directory. Corrected installed workflow JSONs parse and match Dev. Only the three encoding widget values changed in each example. Original 120-check and import verification remains the previous validation baseline; no GPU codec support was established by those CPU checks. Future hardware-specific defaults require an actual encode capability check, because `ffmpeg -encoders` reports compiled encoders rather than usable GPU capabilities.

The user explicitly requested that the installed custom-node folders contain recent upstream plus TWL customizations for the next normal ComfyUI launch. Upstream advanced during this check, so v1.5.0 through `352fc9a` (2026-11-10) was integrated and tested before activation. Core Dev source merge: `cf80e5e`. Runtime candidate `integration/twl-upstream-v1.5.0` is now `1b99135` (initial source integration `56f49b5`) in `CGlide-Upstream-v150`.

**Installed runtime is now active on disk:**

- Core `ComfyUI/custom_nodes/ComfyUI-CGlide`: branch `runtime/twl-upstream-v1.5.0`, commit `1b99135` (source integration `56f49b5` plus corrected encoding defaults). Source and tests match Core Dev; upstream `352fc9a` is included.
- Companion sibling `ComfyUI-CGlide-TWL`: branch `runtime/twl-upstream-v1.5.0`, commit `53044b1`. The existing active-clip find/replace fix is committed here. `CGlide-Dialogue-Dev` / `feature/timestamped-dialogue` was fast-forwarded to the same commit and is clean. Its identical former working edit was retained in a Git stash as an additional backup, not lost.
- New examples are physically present in the installed core's `example_workflows`: `Minimax_h3_Studio.json` and `Minimax_h3_Studio_Regenerate_2K.json`. These include the upstream Regenerate denoise update, with the local H.264/fallback compatibility correction described above.

ComfyUI was confirmed stopped before activation and was left stopped. The normal existing launcher points at this installed ComfyUI tree. Launch normally, then hard-refresh the frontend with Ctrl+F5 to load the new scripts. No user graph/project was edited, no render/ASR/GPU job was queued, no model weights were downloaded, and no remote push or stable-branch promotion occurred. Only the two intended CGlide directories are installed; development worktrees were not added as duplicate custom nodes. Core's pre-existing untracked scratch file remains unchanged. The prior Dev README edit remains unstaged.

### Verification and safeguards

All **120 automated checks pass from the actual installed folders**: 24 core JavaScript, 21 core Python CPU, 68 companion JavaScript and 7 companion Python adapter checks. Existing v1.4.9 assembly/overlap, locked-audio, latent, dialogue creation/Revert, state migration, shared/pinned take and stale-result tests remain covered. Six new checks validate quality levels, assembly progress callbacks and take-delete containment/refusal for current, unrelated, other-project, temp and traversal targets; deletion tests used temporary synthetic files only. No real media was deleted.

Both actual installed packages import with ComfyUI's embedded Python in CPU mode using an in-memory route table, registering all **13 core nodes, 1 companion node and 17 routes**. Important input definitions, including the new quality selector, resolve. This check did not start a listening server or load inference models.

An isolated browser fixture using real core/video/companion modules and a mocked queue verified live render progress through completion, assembly progress/ready banners, Clear continues, Prompt Workspace raw-tag insertion and synchronized edits, selected-clip find/replace, both creator modes/dialogue opening, saved refine preservation on load, upscale 1080p/2x defaults, quality display, numeric-to-quality migration, and destruction cleanup, with no page errors. The original CPU synthetic encode/seam/audio checks still pass. This does not establish real generated-video quality or live legacy-project rendering.

Pre-activation snapshots and preserved local files are outside Git in `<Documents>\Projects\dev\CGlide\_activation-2026-11-10-rbi71yx8`. Prior installed branches `integration/twl-upstream-v1.4.6` and older tested candidates remain available for rollback. Temporary browser evidence is under `%TEMP%\cglide-runtime-sync-20261110`. Local core `main` mirrors upstream; no remote refs were changed.

### Workflow behavior and remaining limits

Glide Join now defaults to `output = clip`; H3 Studio assembles the requested film after the run. Keep the Join chain -> Glide Video chain connection. For cumulative output in a manual/non-Studio workflow, explicitly choose `output = film`. The new encoding quality selector defaults to high; current installed examples use H.264 MP4 after the encoder compatibility correction. Upscale mode intentionally applies its project-wide 1080p/2x defaults when enabled; existing authored refine values are preserved on load. Regenerate 2K weights and GPU output remain optional and unvalidated here. Existing user projects were preserved; evaluate legacy workflow loading, original audio/lip sync and long-chain output normally after launch.

## Previous handoff - 2026-11-09: upstream v1.4.9 integration

Upstream through `3643338` (2026-11-07, v1.4.9 plus follow-up fixes) is integrated locally. Core Dev merge: `7fa31bc`. The runtime candidate is `integration/twl-upstream-v1.4.9` at `ca5f798`, checked out in `<Documents>\Projects\dev\CGlide\CGlide-Upstream-v149`. Its source and tests match Core Dev exactly; no Dev documentation was added by the runtime merge. The previous v1.4.8 worktree/branch remains available. Local core `main` is fast-forwarded to the fetched upstream tip; no remote branch was pushed.

Installed core remains `integration/twl-upstream-v1.4.6` at `5205959`. Installed companion and `CGlide-Dialogue-Dev` remain at `38b2b6d`, with the pending active-clip find/replace fix unchanged. No companion source changes were required. No installed branch switch, ComfyUI restart, GPU job, model download, workflow edit or stable promotion was performed. The user's prior README edit remains unstaged.

### Included and preserved

- Upstream Assemble film, individual clip output, manual Takes selection/pinning, shared render records, portrait-aware upscale targets, Regenerate 2K LoRA support/example workflows, Paste prompts, panel-width and load fixes.
- Upstream Render/Assemble scope box plus TWL Clear continues and duration statistics. Options have their own row to keep the compact panel readable. The upscale-pass toggle remains in upstream's Canvas area.
- Existing dialogue creation/Revert, saved 22/39-frame timing, locked Timeline audio, workspace editing, raw-tag autocomplete, continuation cleanup and resumable rendering capabilities.
- Stale latent scans cover IDs, canvas sizes, take timestamps and pins. Take discovery refuses a changed project/canvas/selection; shared-record caching follows the project object, and its focus listener is removed on node destruction. Assembly restores its button state after canceled discovery and ignores completed UI updates for removed/replaced projects.

### Verification

**114 automated checks passed:** 24 core JavaScript, 15 core Python CPU, 68 companion JavaScript, and 7 mocked companion Python tests. Coverage includes existing creation/Revert and render-loop behavior, single-clip chain reassembly, assembly scope and saved overlap, shared/pinned takes, stale discovery, upscale state persistence, output sockets, node-width protection, real PyAV WAV decoding and latent holds. All core Python modules parse, core JavaScript syntax and the fork-specific whitespace diff pass.

Generated 64x64 clips passed actual CPU H.264 assembly encoding: ten expected frames, ordered segments and overlap trimming. Synthetic audio checks verify exact sample placement and silent padding. CPU tests compare clip output to the cumulative-film seam for all three seam modes. Synthetic LoRA tensors verify fused QKV/SwiGLU row offsets and zero-copy adapter-rank splitting. These tests do not load actual Regenerate weights or validate generated output.

An isolated browser fixture used the real merged core/current companion with mocked graph/API/media. It verified the merged controls and enabled-clip duration, Assemble request payload and disabled-clip handling, native/workspace raw-tag insertion and synchronized editing, active disabled-clip find/replace fallback, both Create clips modes, portrait 1080p serialization as 1088x1920, manual take pinning/shared storage, and removal of popup/focus behavior after node destruction. No page errors occurred. Final controls screenshot was visually inspected. Temporary fixture/evidence is local under `%TEMP%\cglide-v149-check-20261109`.

### Activation and validation limits

Activate only after checking installed worktrees and the render queue. The candidate branch is checked out in its own worktree, so use normal linked-worktree coordination rather than forcing a checkout. Keep the installed companion's pending fix. Python changed: activation requires a full ComfyUI restart and frontend hard refresh.

**Workflow behavior changed upstream:** Glide Join now defaults to `output = clip`, including older workflows with no saved value. A clip file holds only that clip; H3 Studio assembles the requested film after a multi-clip run or a one-clip chain rerender. To retain cumulative output for a manual/non-Studio workflow, explicitly choose `output = film`. Preserve the Glide Join chain -> Glide Video chain connection so assembly can read exact trim metadata. Review the updated upstream example workflows before migrating a saved project; this integration did not rewrite any user's graph.

The v1.4.8 `save_latent` -> `save_latent_in` connection remains optional; unwired Glide Video keeps its own setting. Regenerate 2K is optional and its weights have not been downloaded or tested here. Live ComfyUI loading, real-project legacy migration, long-chain assembly, generated audio preservation/lip sync and actual GPU upscale output still require user evaluation. Earlier render-validation limits remain in force.

## Previous handoff - 2026-10-29: upstream v1.4.8 integration

Upstream through `4a3d60b` (v1.4.8, 2026-10-26) is integrated locally. Core Dev merge: `dd3ee76`. The runtime candidate is `integration/twl-upstream-v1.4.8` at `1a9cd54`, checked out in `<Documents>\Projects\dev\CGlide\CGlide-Upstream-v148`. Its source and tests match Core Dev exactly; no Dev documentation was added by this runtime merge. Both branches include upstream v1.4.7 raw-tag autocomplete/hover previews and v1.4.8 latent controls, recovery, upscale guards and audio decoding fixes.

The installed core remains `integration/twl-upstream-v1.4.6` at `5205959`. The installed companion and `CGlide-Dialogue-Dev` remain at `38b2b6d` with the existing uncommitted active-clip find/replace fix preserved. No companion source changes are needed for this integration. No installed checkout switch, restart, render, push or stable promotion was performed. Runtime activation is a separate next step, after checking both installed worktrees and the queue; v1.4.8 changes Python, so activation needs a full ComfyUI restart and frontend refresh. Existing workflows retain their sockets; optionally wire H3 Studio's appended `save_latent` output to Glide Video's `save_latent_in` to use the new full/tail/off control. Unwired workflows retain Glide Video's existing setting.

The autocomplete conflict was resolved inside the existing shared controller, retaining the version 1 capability and authoritative edit callback. Native and workspace editors both offer raw reference/subject tags; subjects are read from the requesting editor. Native upstream hover previews remain available. Latent recovery now refuses stale responses after project replacement, newer recorded renders, superseding scans or node destruction; pending refresh/retry timers are canceled on destruction.

Verification: **15 core JavaScript tests, 7 core Python CPU tests, 68 companion JavaScript tests and 7 mocked companion Python tests pass**. The new tests exercise raw-tag suggestions, stale/reordered latent scans, the appended output contract, upscale detection and real PyAV packed/planar decoding. A generated 48 kHz stereo WAV passed the forced PyAV fallback with exact channel/sample count, trim and volume; no user recording was used. Existing dialogue creation/Revert, saved 22/39-frame timing, render-loop continuation and resume tests pass. All core Python modules parse and both changed JS modules pass syntax checks. The fork-specific diff passes whitespace checks; upstream's README has inherited trailing whitespace.

An isolated browser fixture loaded the real merged core and current companion modules, with mocked graph/API/media. It verified native/workspace raw-tag insertion, shot-marker suggestions, prompt synchronization, Escape behavior, active disabled-clip find/replace fallback, one Create clips launcher with both modes and the dialogue dialog, native subject-reference hover preview, full/tail/off serialization, and removal of autocomplete/hover/workspace UI on destruction. No fixture page errors occurred; the creator screenshot was visually inspected. This is not live ComfyUI activation or GPU-render validation. Audio preservation, lip sync, sample placement and generated-video quality retain the earlier validation limits. Temporary evidence is local under `%TEMP%\cglide-v148-check-20261029`.

## Local workspace relocation - 2026-10-24

The development worktrees now live under `<Documents>\Projects\dev\CGlide`, where Documents is resolved with `[Environment]::GetFolderPath('MyDocuments')`. Read the workspace-level `AGENTS.md` there for the full directory map and startup checks.

- `CGlide-Dev-Planning`: this core Dev checkout and the current maintained handoff.
- `CGlide-Dialogue-Dev`: the companion dialogue feature checkout; read its README explicitly rather than assuming an installed sibling layout.
- `CGlide-Experiments/h3-image-continuation`: the preserved detached experiment.

Installed core and companion checkouts remain in `ComfyUI/custom_nodes/`. Git registrations were updated, HEADs and refs preserved, and all 111 CPU/model tests passed before and after relocation. The migration report and evidence are beside these worktrees, outside Git. This is a location and verification update; it does not change the feature status or render-validation limits in the handoff below. Recheck current branches and dirty files before work.

## Previous handoff - 2026-10-22

### ASR recovery and progress follow-up - 2026-10-22

The user reported that full-recording Simon transcription failed at Word 10 and requested visible spinning progress plus clearer hints guidance. Companion `fe8ea3c` is installed on the active integration branch. The prior per-word validator rejected Qwen zero-length/overlapping timings. The adapter now preserves every word in indivisible observed phrase spans, keeping uncertain boundaries out of the cut planner. It does not invent word times or discard words. Invalid/nonfinite/reversed/out-of-source and all-zero alignment still fail with specific timing details; review notes explain merged boundaries.

After confirming idle rendering and restarting ComfyUI through Manager, one diagnostic replay used the same full approximately 81-second recording and ASR settings. **Real Qwen transcription succeeded: 31 cues, 173 original words, four zero-length word timings, 169 timed units.** Its actual result passed the planner with the real core frame catalog at both 22- and 39-frame overlap: 13 and 15 clips respectively, all at or below 192 frames, exact spoken-text preservation, and an explicitly displayed approximately 0.142-second unheld final allowance. No video render or project creation was submitted. Private source/transcript diagnostics remain local in temporary storage and are not in Git.

The existing dialogue shell now uses H3 neutral grays and blue accent. A reusable indeterminate spinner/elapsed-time footer stays visible while preparing, waiting, queued or transcribing, with accessible Cancel transcription. It supports reduced motion and cleans up on success, failure, cancellation and dialog destruction. ASR hints is labeled optional and explained as recognition context for names/spellings, unrelated to dialogue text, visuals or timing. Browser fixtures verified animation, elapsed time, visible footer/cancel, success/cancellation cleanup and persistent alignment-review notes, with zero scoped accessibility violations. **68 companion JS and 7 mocked Python adapter tests pass.** Core source is unchanged by this follow-up. The user needs Ctrl+F5 for the frontend; the backend has already restarted with the fix. Video/audio preservation, lip sync and generated continuity still need user render evaluation.


### Activation follow-up - 2026-10-22

The user explicitly authorized installing the prototype for normal ComfyUI testing. Both installed repositories remain on `integration/twl-upstream-v1.4.6`: core `5205959` (creation seam `eca2cd5`, selected from Dev `fd8acbd`, plus current build identity), companion `79b1c30` (prototype plus unified launcher). Stable branches are not promoted. The matching Dev implementation and companion feature branch are retained.

**Create clips** beside Prompt is now the single entry, offering **Timestamped dialogue (prototype)** and **Reference segments (fixed duration)**. Both options and focus return passed isolated browser checks; the chooser had zero scoped accessibility violations. The installed code passed the existing 68 companion JS, 5 mocked Python adapter, and 9 core JS checks. ComfyUI was restarted through its Manager endpoint only after confirming the queue was empty. The restarted API exposes `TWLDialogueTranscribe` with the installed Qwen options. Qwen model directories are present; real model loading/inference remains untested.

Live ComfyUI browser verification used a detached temporary H3 node in an isolated browser: exactly one launcher appeared, both mode choices were present, the dialogue dialog opened with the matching creation API, and missing-source/graph prerequisites were shown. The workflow graph was unchanged, and the queue remained empty. The live dialog had zero scoped accessibility violations with manual contrast-review items. No ASR or GPU render was submitted, and no user project was edited. The user should hard-refresh their own ComfyUI tab (Ctrl+F5) to load the frontend, then test **Create clips -> Timestamped dialogue (prototype)** with a loaded audio recording.

The user clarified that fixed-duration ranges are inadequate as the defining music-video workflow too. Future shared planning should separate boundary strategy (reviewed dialogue/lyric/manual timestamps, later optional beats/sections), source role (locked soundtrack versus audio/video reference), and visual shot/camera design. Fixed ranges remain a fallback. The current prototype builds spoken-dialogue prompts; a general dynamic music-video/reference planner and singing-specific prompt policy are not yet implemented. See the dialogue roadmap's activation/timing clarification.

### Earlier implementation checkpoint (before activation)

The user reported successful Simon zoom rendering across all clips: generally better holding and usable output, with some green tint and darker contrast. This is user-reported output evaluation; the tint/contrast cause has not been diagnosed.

The user authorized pushing outstanding work and resuming the timestamped dialogue creator on 2026-10-22. Both installed v1.4.6 integration branches are now published: core `d11087b`, companion `57bf543`. The two dialogue planning commits through `a3f0c88` were also pushed. At that earlier checkpoint, installed repositories were still on the pre-prototype integration baselines; the activation follow-up above supersedes that state. No stable promotion or GPU job was performed.

Dialogue prototype implementation is in the separate core Dev planning worktree (`TWL-ComfyUI-CGlide-Dev`, now merged with the evaluated v1.4.6 baseline) and companion `C:\Users\steven\Documents\Projects\dev\CGlide\CGlide-Dialogue-Dev` worktree (`feature/timestamped-dialogue`). Matching implementation commits: core `fd8acbd`; companion `e9b846b` (creator implementation `99e6e9b` plus precision/tail clarification). These matching changes are now installed as described in the activation follow-up above.

Implemented: SRT/Qwen timestamp file import/paste and editable review, absolute-time transcript export, optional explicit queued Qwen transcription with genuine word alignment, idle-queue and project-render guards, safe cancellation/stale-result handling, speech-aware H3 frame-grid planning under an 8-second ceiling including overlap, locked Timeline source windows, editable per-clip prompts, project JSON export, and atomic new-project creation with one Revert backup. Shared authored prompt structure is preserved with an explicit `{{dialogue}}` insertion marker; old spoken dialogue must be removed by the user. Nonempty-project append is intentionally unsupported.

Core additions are narrow authoritative commands (`creationSnapshot`, `isRendering`, `createProject`) and saved project `timing` metadata. The snapshot covers source/project state, song, overlap and required graph wiring. New projects record 24 fps and 22/39-frame overlap; native JSON/pack export, import, settings and Revert preserve it. Creation requires the audio VAE, a direct H3 Studio `locked_audio` -> Glide Join connection, and disabled `+ look`. It retains user generation settings and does not queue rendering. A new dialogue project excludes a master song; its special Revert snapshot restores the previous song as well as clips and timing.

Verification on 2026-10-22: **68 companion JavaScript tests, 5 mocked backend Python tests, and 9 core creation/integration JavaScript tests passed**. Synthetic source-sample planning checks cover both overlap settings; these model timing metadata and do not execute the actual GPU audio path. Isolated browser fixtures checked transcript entry, multi-clip preview, edited-prompt export/create, stale-clock refusal, idle-queue waiting/cancellation, source-change warnings, UTF-8 file import/refusal, and a mocked aligned-ASR response with an explicit source offset. Scoped accessibility: zero violations, with manual contrast-review items. JavaScript syntax and whitespace checks passed. **Real Qwen inference, real ComfyUI project loading, saved-project GPU rendering, lip sync, sample placement and long-chain output quality remain unvalidated.** The final frame-grid allowance is displayed as an unheld audio tail, not guaranteed silence; H3 may generate sound there, so trim it in post against the source. Text transcript exports preserve supplied precision; SRT uses milliseconds. H3 audio latents have a 40 Hz clock; measure actual joins against the original recording. Do not describe the prototype as render-tested.

Next: evaluate the matching prototype builds with a short saved Simon test project. Compare locked Timeline audio with Song mode before treating Timeline as an established default. Check missing-model errors and one explicit Qwen transcription, source offset, word alignment, export/reload at 22 and 39 frames, and Revert. Render at least three linked clips and assess original audio, skipped/repeated words, lip sync, continuity, and tint/contrast separately. Do not interrupt ongoing rendering, change installed branches, or restart ComfyUI without the relevant user instruction.

Read this section first in a new session, then the roadmap's latest implementation checklists and symbol-based conflict inventory. Earlier dated decisions explain history; they do not override later explicit decisions or the current implementation.

### Historical baselines through 2026-10-17 (superseded above)

- Core fork: `C:\ComfyUI-Easy-Install\ComfyUI\custom_nodes\ComfyUI-CGlide`, branch `TWL-ComfyUI-CGlide-Dev`; latest pushed baseline `da15f03`, including workspace timed-media editing. Confirmed on origin on 2026-10-11.
- Companion: sibling `ComfyUI-CGlide-TWL`, branch `main`; latest pushed baseline `a1148a3`, including prompt-helper collapse and timed-media preview/editing. Confirmed on origin on 2026-10-11. This is the separate companion repository's main, not the core fork's upstream-mirror main.
- User real-render testing of the batch creator succeeded. Neither core `main` nor the stable `TWL-ComfyUI-CGlide` branch was promoted. Do not promote without an explicit request.
- On 2026-10-12 the user authorized committing and pushing the pending core Dev and companion main batch: render/workspace duration statistics, atomic prompt updates, bulk section editing, global find/replace with find statistics and highlighted previews, Apply & close / Apply & continue, and informative render-handoff errors. Resolve the new commit IDs from Git; the hashes above are the preceding baselines. Recheck both worktrees and remote tips at the start of future work.

### Implemented and ready for user evaluation

- Focused Prompt Workspace with clip management, shared font controls, reference drawers, native autocomplete, prompt highlighting/status, reference copying, camera helpers, and undo-preserving insertion.
- Compact visual/audio reference templates and mode-specific starters. Existing authored prompt formats and opening instructions are preserved rather than silently converted.
- Project New choices: keep the visible clip, start completely clean, or cancel. Clean clears prompt/reference slots/continuation but keeps settings and graph wiring; native Revert backs up even an unlisted clip. Disk media is not deleted.
- Native audio/video Start, End, and Duration fields in decimal seconds. Continuation tails remain locked; effective video-reference frame counts still follow H3 rules.
- Companion **Batch clips** beside the Prompt heading: use a loaded audio/video reference in Omni mode, fixed source subranges, default 8-second segments, shared images/settings, keep/discard tail, and editable music-video/person-replacement/reinterpretation/custom templates. Preview, append with Revert, or export standalone `.h3proj.json`; no automatic render or file splitting.
- Both native and workspace clip menus provide select-all/deselect-all and bulk enable/disable/link/unlink actions.
- Local evaluation batch: independently collapse the Prompt structure/Dialogue/Reference templates/Camera direction helper region with an edge chevron; preview audio/video references in native media controls; edit Start, End, Duration, and video soundtrack use through a narrow authoritative core command.
- Local evaluation batch: show queued clip count and summed seconds beside native Render for the selected scope; show enabled/total clip count and enabled summed seconds beside Clips in Prompt Workspace.
- Local evaluation batch: select one or more workspace clips, choose **Edit sections**, then preview and atomically replace or append Summary, Soundscape, or Music. Other sections remain byte-for-byte outside normalized section boundaries; stale previews refuse the whole apply and successful applies create one project Revert snapshot.
- Local evaluation batch: **Find/replace** searches prompt text across selected, enabled, or all clips, with literal matching by default, optional case/whole-word/regex modes, per-clip preview inclusion, excerpts and counts, atomic stale refusal, and one Revert snapshot. It does not touch clip names or media paths.
- Find previews show total matches and the number of matching clips, with red removal / green insertion highlights. **Apply & continue** keeps the dialog open and requires another preview; **Apply & close** returns to the workspace. **Edit sections** selects the active clip when no clip checkboxes are selected.
- Render handoff failures now identify the missing predecessor output and explain the relevant recovery: re-render/include the predecessor, restore its file, unlink the current clip, or disable `+ look` when that was the handoff being attempted. The raw `adopt_output 404` remains available as structured console metadata rather than being the user-facing message.

### Verification and next work

`npm test` in the companion passed all **52 tests on 2026-10-12**, including section editing and literal/regex find-replace behavior, whole-word and case modes, exact before/after highlight ranges, empty removal, stale-guarded multi-clip planning, and invalid/zero-width refusal. Earlier targeted isolated browser checks covered video preview, timing edits synchronized back into native H3 Studio, and zero scoped accessibility violations. The user accepted the corrected prompt-helper chevron and timed-media changes, which are now pushed. Interactive verification of the new duration statistics, bulk section editor, and find/replace modal remains pending; the latest isolated browser launch failed locally before page load, and no canvas, queue, project, or render interaction occurred. Syntax and whitespace checks passed. The user separately reported successful real-render batch testing.

Immediate priority is user evaluation, not additional speculative features:

The user reported that find/replace works and confirmed on 2026-10-17 that Apply & continue works. The Edit sections activation fix still needs user confirmation; do not describe it as browser-verified.

2026-10-17 follow-up: Prompt Workspace audio/video reference previews now include waveform trim handles, synchronized numeric fields, keyboard adjustment, and preview seeking. The user authorized commit/push on 2026-10-17. Companion implementation commit `9465a93` is pushed to companion `main`; the core change is documentation only. All 52 companion tests, JavaScript syntax checks, and whitespace checks pass. Isolated browser fixtures using synthetic audio/video verified waveform decoding, real pointer dragging, keyboard bounds, numeric-field synchronization, preview seeking, the existing Apply timing request payload, selected-range playback, and cleanup; the trim component had zero scoped accessibility violations. These checks did not load a real ComfyUI project, run GPU jobs, or validate generated output. No stable promotion is authorized.

1. Render a real audio-source batch with a shared identity/style image. Check reference windows, audio reuse, clip naming, and no unintended extra references or continuation.
2. Render a real video-source batch with a replacement identity image. Check range/frame behavior and retained source soundtrack selection; generation is not guaranteed precise compositing.
3. Inspect the final shorter segment and post-production timing. Fixed source-clock ranges do not imply exact rendered duration or automatic music synchronization. H3 render/frame spans and effective reference frames differ; trim/pad and use the original audio as master in post.
4. Check import of exported JSON and media accessibility; `dur` is full-source duration, `start`/`end` are numeric seconds. Export does not bundle media. Clips default to unlinked with no prior output history.
5. Exercise New/clean/Revert and typed trims in a saved test project. Save important work first. Extremely short final batch remainders are refused under Keep; discard them or adjust the range.

Future roadmap items remain unimplemented unless explicitly checked: project-load preserve/replace reference policies; graph-connected First/Last mode detection; saved custom-template management; optional grid-fit/beat/scene segmentation; seed hunting; prompt input/output node integration; screenplay PDF breakdown and coverage planning. A new session should triage reported failures first and not assume these features already exist.

### Safe continuation

- Read root `AGENTS.md`, this README, [roadmap](roadmaps/cglide-customization-roadmap.md), and the companion README. Keep private feature UI in companion files; add only necessary generic authoritative commands in core.
- Inspect both Git worktrees before edits. Do not overwrite unrelated changes, restart active renders, promote stable branches, push, or prepare upstream PRs without the relevant user request.
- Recheck the roadmap's core symbol inventory before upstream integration. Recent hotspots include `newProject`, its cancelable choice event, `trim`, `projectNavigation.appendClips`, and `clipSettings.framesForSegment`.
- Maintain historical decisions alongside a dated current checkpoint; correct obsolete descriptions instead of allowing two conflicting active specifications.
- For browser validation use the agent-browser skill and a named isolated session. Do not attach to the user's active render session or queue real GPU jobs without authorization.

Suggested opening prompt for the next chat:

> Continue CGlide/TWL from the 2026-10-22 handoff in the separate Dev planning worktree. Read the current README, dialogue roadmap, core conflict inventory and companion feature README. The installed integration branches remain on the evaluated v1.4.6 baseline; the matching dialogue prototype is on core Dev and companion feature/timestamped-dialogue. Do not switch installed branches or restart/interrupt rendering without my instruction. My next evaluation result/request is: [describe it].

## Layout

- `upstream-proposals/`: issue and pull-request drafts intended for discussion with the upstream maintainer
- `roadmaps/`: TWL architecture and customization planning
- `decisions/`: future decision records explaining important implementation choices
- `research/`: future technical investigation notes
- `templates/`: reusable local development files that should not be committed at the repository root

## Branch rules

- Keep `main` identical to `upstream/main`.
- Commit these documents only to `TWL-ComfyUI-CGlide-Dev`.
- Create every upstream `pr/*` branch directly from `upstream/main`.
- Never merge a TWL branch into an upstream pull-request branch.

Before opening an upstream pull request, verify its complete diff:

```powershell
git fetch upstream
git diff --name-status upstream/main...HEAD
git log --oneline --no-merges upstream/main..HEAD
```

No path under `dev-docs/` should appear in that diff.

## Public visibility

Branches pushed to a public fork are public. Do not store credentials, private conversations, confidential material, or sensitive session transcripts here. Put confidential development material in a separate private repository.

## Local-only files

The root `AGENTS.md`, raw agent sessions, and scratch output are intentionally local-only. They are excluded through `.git/info/exclude`, which does not alter the upstream repository's committed `.gitignore`.

Use `templates/AGENTS.md` to recreate the root `AGENTS.md` in another clone or worktree.
