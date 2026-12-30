# Read the loop presets from Egbe

The Egbe plugin does not bundle this folder's files or `references/loop.schema.json`.
Read the current ones from Egbe:

- Catalog, with each preset's ID and `offerWhen`:
  `egbe_skill(name="egbe-os-product-routines", resource="references/presets/index.json")`
- One preset's guide: the same call with `resource="references/presets/<id>.md"`
- One preset's definition, to save it as a business loop: `resource="references/presets/<id>.json"`
- Linked list of presets: `resource="references/presets/index.md"`
- Loop schema: `resource="references/loop.schema.json"`

Without the `egbe_skill` tool, request the same path without a key:

`curl -fsSL https://egbe.dev/skills/egbe-os-product-routines/resources/references/presets/index.json`
