---
name: cinematic-prompt-contract
description: Compile a structured cinematic concept-art brief into one coherent, reference-aware image prompt and validate framing, aspect ratio, reference ownership and hard constraints before a separately authorized generation. Use for original narrative keyframes or environment concept art, not for copying a private project, invoking an image model or editing assets.
---

# Cinematic Prompt Contract

Prepare a single image request for a specific shot. This skill neither generates nor uploads images. It is provider-neutral and works offline using Python 3.9+.

1. Clarify the authorized shot, story beat, confirmed facts, permitted changes and what is unknown. Do not treat an inspiration image as a fact or infer authorization from a reference.
2. Read [the input contract](references/contract.md). Start from [the fictional example](assets/railway-station.json) and express the intended framing, camera, composition, visible action, lighting, materials and hard constraints. Use a reference label and explicit attribute ownership for each independently authorized asset; the compiler does not open reference files.
3. Run `python3 scripts/compile_prompt.py validate brief.json`; resolve concrete conflicts without inventing missing facts. Run `python3 scripts/compile_prompt.py compile brief.json` to obtain the one prompt. Run these commands from the skill directory or use the corresponding script path.
4. Review the output for physical and narrative coherence: camera position governs perspective; motivated light governs shadows and atmosphere; focus follows the selected subject plane; character action responds to visible circumstances. Generic enhancements belong to their original dimension, not a second contradictory prompt.
5. Keep confirmed identity, scene and prop constraints intact across revisions. The script checks only declared structural conflicts; inspect actual images, composition, motion and permissions separately if the user authorizes the next step. No automatic retry, upload, provider invocation or model fee follows from validation.
