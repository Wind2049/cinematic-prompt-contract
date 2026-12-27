# Contract v1

A UTF-8 JSON object declares only the fields below. The offline script rejects unknown/missing fields, duplicate JSON keys, duplicate ownership and the listed structural conflicts. Use the included fictional example as a starting point.

- `version`: integer 1.
- `goal`, `story_beat`: describe one separately authorized still, including what visibly changes or is at stake.
- `confirmed_facts`, `allowed_changes`: unique declarative strings. Required preserved facts must match confirmed facts. Empty changes are valid.
- `shot`: `scale`, `framing`, `aspect_ratio` (width:height), `camera` (position, orientation, virtual field of view). Supported pairs: establishing/environment; wide/whole-subject or environment; full/head-to-toe; medium/waist-up; medium-close/chest-up; close-up/face or detail; extreme-close-up/detail. These are this contract's shorthand, not universal cinematography terminology.
- `references`: zero or more objects with unique `label`, `subject`, `role`, and `attributes`. A label denotes an already authorized asset, not a path or upload. Each subject/attribute pair has one owner:
  - identity: face, hair, body, costume
  - environment: architecture, terrain, environment-materials
  - prop: prop-shape, prop-function, prop-surface
  - lighting-style: illumination, palette, rendering
  - spatial-layout: camera, blocking, scale
- `composition`, `performance`, `lighting`, `materials`, `optics`, `atmosphere`: nonempty scene-specific descriptions. For an empty environment explicitly describe absence of characters. Respect geometry, physical contact and light sources; treat numerical lens values as design choices, not measured render facts.
- `enhancements`: zero or more `{dimension, detail}` objects. Dimensions are exactly the six dimensions above. Surrounding whitespace on the dimension is normalized consistently. One detail per dimension; integrate it beneath the relevant body rather than appending a separate enhancement prompt. Identical normalized wording is rejected.
- `hard_constraints`: `aspect_ratio` (must be mathematically equivalent to the shot ratio), `must_preserve` (nonempty subset of confirmed facts, not also allowed to change), `forbid` (unique optional labels: text, logos, extra-people, extra-props, collage, watermark, unmotivated-light).

Plain-text fields may contain ordinary multiline prose using LF, CRLF, or lone CR, but not Markdown headings: the compiler owns the section structure and explicitly rejects heading-like input rather than discarding it.

The compiler cannot decide whether arbitrary natural language is true, whether two paraphrases conflict, whether photos are licensed, whether a model follows the prompt, or whether a generated image is visually good. Human/agent review must compare output and authorized sources, preserve intent and refuse to fabricate missing facts. It does not read assets, call providers, or send text anywhere. Prompt compilation is not authorization to generate or publish.
