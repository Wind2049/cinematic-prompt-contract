# Cinematic Prompt Contract

**Turn a structured cinematic brief into one consistent, reference-aware image prompt before generation.**

[English](#why-use-it) · [简体中文](#中文说明) · [JSON contract](skills/cinematic-prompt-contract/references/contract.md) · [Complete example](skills/cinematic-prompt-contract/assets/railway-station.json) · [Agent Skill](skills/cinematic-prompt-contract/SKILL.md)

An offline, model-independent Agent Skill and Python CLI for concept artists, visual developers, storyboard teams, and AI filmmaking workflows. It catches a narrow set of deterministic conflicts before an image generation request is handed off. It does not generate images or access providers.

- **Structured input:** one versioned JSON brief per still, with narrative intent, framing, factual constraints and reference ownership.
- **Deterministic output:** one plain-text, Markdown-sectioned prompt; enhancements appear inside the appropriate cinematic dimension.
- **Fail before generation:** conflicting framing, aspect ratio or reference ownership produces an error and no prompt.
- **Local by design:** Python 3.9+, standard library only; no model call, API key, network request or asset reading.

## Why use it?

Free-text prompts can mix framing constraints, character references, visual effects and preservation instructions so that their intended responsibilities become unclear. This contract separates those concerns and checks their declared relationships before combining them.

| Cinematic concern | Input design | Structural check or output |
| --- | --- | --- |
| Story and scope | Goal, story beat, confirmed facts, permitted changes | Preserve only confirmed facts; no explicit preserve/change collision |
| Camera and framing | Shot scale, framing, aspect ratio, camera description | Supported scale/framing pair; equivalent aspect ratios |
| Reference ownership | Subject, role, attribute list | Each subject/attribute pair has one owner |
| Visual craft | Composition, performance, lighting, materials, optics, atmosphere | Exactly the six named dimensions; nonempty plain-text descriptions |
| Enhancement | One optional detail for each dimension | Reject duplicate dimensions or normalized wording; integrate into the relevant section |
| Hard constraints | Preserved facts and allowed forbidden-feature labels | Explicit exclusions; no unknown vocabulary |

This is a structural preflight, not a claim that the subsequent model will follow a prompt or produce a good image.

## How it works

```mermaid
flowchart TD
    A["One cinematic still: JSON brief v1"] --> B["Read and parse UTF-8 JSON"]
    B --> C{"Contract validation"}
    C -->|Invalid| X["Exit 2; error on stderr; no prompt"]
    C -->|Valid| V["Validate mode: confirmation"]
    C -->|Valid| D["Compile mode: assemble 11 sections"]
    D --> E["Integrate enhancements into their original sections"]
    E --> F["One deterministic prompt on stdout"]
    F --> G["Review actual assets, physics, narrative and permissions separately"]
    G -.-> H["Optional external generation: not part of this repository"]
```

The compiler has no connection to an image provider. The last step is outside this project's scope and requires an independently authorized workflow.

### Reference ownership

Every label denotes an externally authorized reference. It is metadata, **not an upload or a path**. References may describe the same subject if their attributes do not overlap.

```mermaid
flowchart LR
    I["A: Traveler / identity"] --> IA["face · hair · costume"]
    E["B: Station / environment"] --> EA["architecture · environment-materials"]
    L["C: Station / lighting-style"] --> LA["illumination · palette"]
    IA --> K["Unique owner per subject + attribute"]
    EA --> K
    LA --> K
    K --> P["Reference ownership section"]
```

| Role | Permitted attributes |
| --- | --- |
| `identity` | `face`, `hair`, `body`, `costume` |
| `environment` | `architecture`, `terrain`, `environment-materials` |
| `prop` | `prop-shape`, `prop-function`, `prop-surface` |
| `lighting-style` | `illumination`, `palette`, `rendering` |
| `spatial-layout` | `camera`, `blocking`, `scale` |

## Quick start

Requirements: **Python 3.9+**. No package installation is required. From the repository root:

```sh
git clone https://github.com/Wind2049/cinematic-prompt-contract.git
cd cinematic-prompt-contract

python3 skills/cinematic-prompt-contract/scripts/compile_prompt.py validate skills/cinematic-prompt-contract/assets/railway-station.json
python3 skills/cinematic-prompt-contract/scripts/compile_prompt.py compile skills/cinematic-prompt-contract/assets/railway-station.json
```

The `validate` command prints `Valid structural contract.`. The `compile` command prints the complete compiled prompt. To save the result to a separate file:

```sh
python3 skills/cinematic-prompt-contract/scripts/compile_prompt.py compile skills/cinematic-prompt-contract/assets/railway-station.json > prompt.md
```

The CLI does not write a prompt file by itself; this redirection is a shell operation you control. Use a fresh destination to avoid overwriting an existing file.

## Interface: input and output

### CLI

```text
python3 skills/cinematic-prompt-contract/scripts/compile_prompt.py {validate,compile} BRIEF.json
```

| Mode | Accepted input | stdout on success | Exit status |
| --- | --- | --- | --- |
| `validate` | Regular UTF-8 JSON file, max 1,000,000 bytes | `Valid structural contract.` | `0` |
| `compile` | Same JSON; validates before compiling | Eleven Markdown-headed text sections | `0` |
| Invalid contract / unreadable file | Same entry point | No output; error on stderr | `2` |

Non-regular files are rejected; a symbolic link to a regular file is accepted. The byte limit is enforced on the opened file and on the bounded read. Malformed arguments are handled by the standard-library argument parser. No network, model, credential or image inputs are involved.

### JSON input

Every top-level field is required. Unknown and duplicate JSON keys are rejected. The full definitions and exact enumerations are in [Contract v1](skills/cinematic-prompt-contract/references/contract.md).

| Field | Type | Meaning |
| --- | --- | --- |
| `version` | integer | Exactly `1` |
| `goal`, `story_beat` | string | One still and its narrative reason |
| `confirmed_facts` | array of strings | Nonempty, unique factual constraints |
| `allowed_changes` | array of strings | Unique permitted changes; may be empty |
| `shot` | object | `scale`, `framing`, `aspect_ratio`, `camera` |
| `references` | array of objects | `label`, `subject`, `role`, `attributes`; may be empty |
| `composition` | string | Spatial relationships, visual emphasis, occlusion |
| `performance` | string | Subject action, gaze or deliberate absence of subjects |
| `lighting` | string | Motivated sources, direction, intensity and color |
| `materials` | string | Surface response and texture |
| `optics` | string | Focus plane, depth and optical behavior |
| `atmosphere` | string | Physical media and effects |
| `enhancements` | array of objects | `dimension`, `detail`; may be empty; one detail per dimension |
| `hard_constraints` | object | `aspect_ratio`, nonempty `must_preserve`, optional exclusions in `forbid` array |

Strings must be nonempty, plain text rather than Markdown headings. Heading rejection recognizes LF, CRLF, and lone CR line endings; ordinary multiline prose is preserved. Aspect ratio components are integers from 1 to 999, formatted width:height. `2:3` and `4:6` are equivalent. See the full contract for allowed shot-scale/framing pairs and exclusion labels.

### Example: fictional railway station

The complete runnable [railway-station.json](skills/cinematic-prompt-contract/assets/railway-station.json) is synthetic. Below is an **excerpt**, not a complete valid input:

```json
{
  "shot": {
    "scale": "medium",
    "framing": "waist-up",
    "aspect_ratio": "2:3",
    "camera": "Three-quarter side view, eye level, 42 mm virtual field of view, controlled foreground framing."
  },
  "references": [
    {"label": "Synthetic reference A", "subject": "Traveler", "role": "identity", "attributes": ["face", "hair", "costume"]}
  ],
  "lighting": "Overcast sky lights the glazing; a warm station lamp introduces a restrained reflected accent.",
  "enhancements": [
    {"dimension": "lighting", "detail": "Preserve highlight texture without crushing the shadow detail."}
  ]
}
```

The actual full example compiles to 11 named sections: objective/story, framing/camera, confirmed facts/changes, reference ownership, composition, performance, lighting, materials, optics, atmosphere and hard constraints. From its real CLI output:

```text
## Reference ownership
- Synthetic reference A: Traveler; identity only: face, hair, costume.
- Synthetic reference B: Station; environment only: architecture, environment-materials.
- Synthetic reference C: Station; lighting-style only: illumination, palette.
References constrain only their listed attributes.

## Motivated lighting and color
Overcast sky lights the glazing; a warm station lamp introduces a restrained reflected accent.
Preserve highlight texture without crushing the shadow detail.
```

Notice that the lighting enhancement is inserted beneath lighting, not appended as a second competing prompt.

### Failure example

The included [invalid-reference.json](skills/cinematic-prompt-contract/assets/invalid-reference.json) makes its identity reference claim `architecture`. That belongs to the environment role, so compilation must fail.

```sh
python3 skills/cinematic-prompt-contract/scripts/compile_prompt.py compile skills/cinematic-prompt-contract/assets/invalid-reference.json
```

Actual stderr:

```text
Invalid contract: reference synthetic reference a attributes conflict with its role
```

Exit status **2**, empty stdout. Resolve the incorrect responsibility in the input before compiling again. A failure does not trigger a second provider attempt.

## Use as an Agent Skill

Copy the complete [skill directory](skills/cinematic-prompt-contract/) into your compatible agent's skill directory according to that client's documented installation procedure. Keep `SKILL.md`, `scripts/`, `references/` and `assets/` together. There is no package or registry installation claimed.

An agent should read the contract, prepare a brief from confirmed facts, run validation, compile one prompt, and review the result with actual authorized assets. This repository provides that workflow and CLI; it does not expose an HTTP API or register an MCP server.

## Verify locally

```sh
python3 -B -m unittest discover -s tests -v
```

The suite covers deterministic output, incorrect framing and ratios, reference responsibility conflicts, preserve/change conflicts, duplicate enhancements, Markdown heading injection, duplicate JSON keys, and successful and failed CLI compilation.

## Scope and limitations

- **Checks:** declared structural consistency, field completeness, reference attribute ownership, explicit hard-constraint conflicts and enhancement placement.
- **Does not check:** truth of story facts, asset contents or licensing, conflicting paraphrases, physically impossible geometry, provider behavior, visual quality or authorization.
- **Does not do:** call a model, open reference assets, upload images, generate or edit images, publish content, or incur provider fees. A separate generation workflow must be authorized and reviewed.

## 中文说明

**影视提示词合同是生成前的结构验证与编译工具，而不是生图模型。** 适合概念原画、影视关键帧、视觉开发、分镜以及 Agent 自动化制作流程。把一次镜头意图和不可变事实、可变项、景别画幅、参考图职责、光影材质与强化内容组织成版本化 JSON，再编译成一份有固定层级的提示词。无需 API、网络或第三方 Python 依赖。

### 输入、原理与输出

| 输入维度 | 作用 |
| --- | --- |
| 剧情与事实 | `goal`、`story_beat`、`confirmed_facts`、`allowed_changes`，分清已确认事实与许可变化 |
| 镜头与构图 | `shot`、`composition`，约束景别、取景、画幅及空间关系 |
| 参考职责 | `references`，按主体与属性确定唯一责任，身份图不负责建筑等环境属性 |
| 人物与成像 | `performance`、`lighting`、`materials`、`optics`、`atmosphere` |
| 强化和硬约束 | `enhancements` 按原维度合并；`hard_constraints` 保留确认事实、画幅及禁项 |

上方两张流程图分别展示输入校验到输出的完整数据流，以及人物、场景和光影参考职责的分离。[真实输入样例](skills/cinematic-prompt-contract/assets/railway-station.json)包含所有必填字段；[完整字段合同](skills/cinematic-prompt-contract/references/contract.md)定义实际可用枚举。

**使用方法：** 在仓库根目录执行上面的 Quick start 命令。 `validate` 成功返回退出码 0 和校验提示； `compile` 成功输出 11 个 Markdown 区块（增强内容归入对应维度）；输入冲突返回退出码 2、stderr 错误、无提示词输出。示例只使用虚构场景及文本参考标签，不含真实图片。

**边界：** 本工具不能验证真实素材、物理与叙事的合理性、版权授权或生图质量，也不会上传素材、调用模型或产生模型费用。结构通过不代表生成已获授权或最终画面合格。

## License

MIT. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
