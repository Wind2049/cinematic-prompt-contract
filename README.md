# Cinematic Prompt Contract v0.1

A small, offline, provider-neutral Agent Skill and Python CLI for compiling structured cinematic concept-art briefs. It validates declared shot framing, aspect ratio, reference attribute ownership and narrowly defined hard constraints, and integrates enhancement details into one prompt. It never generates or uploads images, contacts a model, reads reference assets or requires credentials.

## Quick start

Python 3.9+; no third-party Python dependencies.

```sh
python3 skills/cinematic-prompt-contract/scripts/compile_prompt.py validate skills/cinematic-prompt-contract/assets/railway-station.json
python3 skills/cinematic-prompt-contract/scripts/compile_prompt.py compile skills/cinematic-prompt-contract/assets/railway-station.json
python3 -B -m unittest discover -s tests -v
```

An invalid brief exits 2 and emits no prompt. Try the included `invalid-reference.json` example. The fictional railway-station brief contains only written, synthetic reference labels; no reference images or private project data are bundled.

## Skill installation

The self-contained directory `skills/cinematic-prompt-contract/` uses the Agent Skills convention (required YAML name and description in SKILL.md, relative scripts/references/assets). Copy that directory into your compatible agent's skills directory, retaining its structure. It is suitable for packaging as an Agent Skill; this local version has not been registered in a registry.

## What is validated

The tool rejects incompatible shot-scale/framing pairs, conflicting aspect ratios, a reference claiming an unsupported attribute, duplicate attribute owners for the same subject, unconfirmed preservation, explicit preservation/change collisions and duplicate enhancement dimensions or identical normalized wording. Embedded Markdown headings are explicitly rejected to keep the compiler's section structure unique. Surrounding whitespace on enhancement dimensions is normalized without dropping the detail. The generated prompt retains one coherent section per cinematic dimension.

This is a declared structural contract, not a semantic proof or perceptual judge. A valid brief can still contain inaccurate facts, conflicting paraphrases, unlicensed references, physically impossible geometry or a poor image. Review against authorized assets and scene intent; do not treat validation as permission to upload, generate or publish. The CLI does not invoke external software, providers or tools.

## 中文摘要

一个离线、模型无关的影视原画提示词 Skill。先把镜头叙事、构图、机位、角色和参考职责、画幅、光材、强化与硬约束写成 JSON，再验证和编译唯一提示词。不连接模型、不读取素材、不产生费用。结构检查不能代替真实视觉、授权及叙事判断。

## License

MIT; see LICENSE and NOTICE.
