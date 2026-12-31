---
name: egbe-os-images
description: Generate or edit images, keep a character consistent across them, or find stock photography and illustrations.
metadata:
  egbe-when: "Use when a product, website or campaign needs visuals."
  egbe-visible: "true"
  egbe-title: "Images"
  egbe-description: "Generate images or find stock photography for your product, website and advertising."
  egbe-category: "AI & data"
---

<!-- egbe-mcp-connection:v1 -->
This skill comes with the Egbe plugin. If this project has its own installed copy
of the skill, use that copy instead. Otherwise make every Egbe API call it
describes with the Egbe connector: `egbe_read` for GET and `egbe_write` for POST,
PUT, PATCH and DELETE (with `method`). Pass the API path (for example
`/me/limits`), query parameters in `query` and the JSON body in `body`. Leave out `OS_URL`, the Authorization header, `.env.local`,
`egbe-curl.py` and catalog update checks; the connection authenticates and
identifies the request. Also pass the `business` that `egbe_setup` returned.
Where this skill sends an `Idempotency-Key` header, pass the same value as
`idempotency_key` and reuse it when retrying. A result with a `continuation`
holds one part of a long body; read the next part with `egbe_read`, the same
`path` and `business`, and that `continuation`.
Read bundled files beside this `SKILL.md`. For published skill resources on
Egbe OS, use `egbe_skill`. Follow "Files downloaded on demand" for listed downloads.

Publishing works through the connector: commit the app's files with the JSON
commit requests in `egbe-os-git` ("Without a terminal") and deploy the returned
commit SHA; no git push or workspace setup is needed. A step that needs a local
project key or a bundled script, such as a local `npx convex deploy`, needs a
set-up project workspace. In a persistent
project workspace that is not set up yet, set it up as the `egbe-setup` skill's
project setup describes.
Without such a workspace, or if it refuses, tell the founder that this step needs
an agent with a set-up project folder, and continue with the rest of the work.

If the connector's tools (`egbe_read` and the other `egbe_*` tools) are not
available, the plugin's connector is not signed in on this Claude account. Tell
the founder how to connect it, as the `egbe-setup` skill describes, rather than
saying Egbe is unavailable.

The connector's tools work even where this environment's shell cannot reach
Egbe: their calls travel through Claude, not through the shell's network. A step
that runs in the shell, such as a bundled script, a `git push` to Egbe's Git
endpoint or a deploy upload, needs the shell to reach the Egbe host
(`egbe.dev`). If a proxy or allowlist refuses that request before Egbe
answers, for example HTTP 403 on CONNECT or curl status `000`, follow the Claude
network recovery in
`egbe_skill(name="egbe-os-quickstart", resource="references/environment.md")`:
the founder allows that host for Claude's code execution or continues in Claude
Code on their own computer. Code can also be published without the shell by
committing through the connector (`egbe-os-git`, "Without a terminal"). Until
the shell step or that commit and its deploy succeed, do not report the work as
published: a Claude Artifact or a local preview is not an Egbe deployment.

The harness can also refuse a step before Egbe answers: a denied file read or
command (`EPERM`, `operation not permitted`), a certificate error, or a connector
call that fails as a whole with HTTP 403. Read the affected operation's own
result. An explicit harness denial leaves that step pending even when an outer
tool reports exit 0 or other work succeeds. Egbe's own refusals of an API request
come back as a result with a `status` and Egbe's `message`, and the `egbe_skill`
tool never answers 403. Egbe refuses a whole call with 403 only for a browser
`Origin` it does not accept, so such a 403 most likely comes from the harness, a
proxy or a policy in front of Egbe. Don't retry it in a loop, route around it or
disable certificate verification. If `egbe_skill` was refused, read that skill
from an installed Egbe catalog or plugin copy, if this session has one. Name the
blocked file, command, host or tool and ask the founder to allow it, or to trust
the host through the environment's network setting. Then continue the work that
doesn't need it and say what waits on that permission. While `egbe_skill` works,
`egbe-os-quickstart`'s `references/environment.md` lists these cases.


# Images

When using a shell, submit each Egbe request in its own tool call. See
[harness-rejected commands](https://egbe.dev/skills/egbe-os-quickstart/resources/references/environment.md#harness-rejected-commands).

Image generation and stock image search through Egbe OS. Authenticate with
`Authorization: Bearer $OS_API_KEY`. The provider keys live on the gateway —
you never handle them.

Base URL: `https://egbe.dev`.

Use only the `OS_URL` and `OS_API_KEY` supplied to the current workload. Product
server code reads those same names; the Site Gateway injects a separate product
identity automatically. Never mint or deploy an image-specific key, and never
introduce `IMAGE_API_KEY` for this OS capability.

## Through the Egbe connector

The connector refuses image generation and editing (`/images/generations`,
`/images/edits`). Through it, use
[stock image search](references/stock-images.md) or an image the founder
supplies at a public HTTPS URL. Generating an image needs a project workspace
connected with the business's Egbe key: in a persistent project workspace not
set up yet, call `egbe_local_setup`; otherwise offer stock or the founder's own
image and say that generation needs such a workspace.

Available options:

- [Image generation](#generate) from a text prompt.
- [Editing and reference images](#edit-or-keep-a-character-consistent): change an
  image, or keep the same character, product or logo across several.
- [Stock image search](references/stock-images.md) through Pixabay.

## Generate

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/images/generations" -s -X POST  \
 -H 'Content-Type: application/json' \
  -d '{"prompt":"a minimalist logo of a fox, flat vector","model":"gpt-image-2.6-flare"}'
```

Response:

```json
{
  "model": "gpt-image-2.6-flare",
  "backend": "litellm",
  "size": null,
  "images": [{
    "b64_json": "<base64>",
    "mime_type": "image/png",
    "url": "https://supabase.hz.gcp.egbe.dev/storage/v1/object/public/img_<you>/gen/<id>.png",
    "stored": true
  }],
  "count": 1
}
```

Each image is also **saved to your own image bucket** and gets a stable public
`url` (`stored:true`) — use it directly on landing pages, no re-upload needed.
If storage is briefly unavailable the image still comes back as base64 with
`stored:false`; just retry later if you need the URL.

Save the first image:

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/images/generations" -s -X POST  \
 -H 'Content-Type: application/json' \
  -d '{"prompt":"a red apple on a wooden table"}' \
| python3 -c 'import sys,json,base64; d=json.load(sys.stdin)["data"]; open("out.png","wb").write(base64.b64decode(d["images"][0]["b64_json"]))'
```

## Edit or keep a character consistent

`POST /images/edits` takes the same fields as generation plus `images`: 1–4
PNG, JPEG or WebP references, at most 10 MiB each and 20 MiB together. Give each
as `content_url` (a public HTTPS URL, such as a stored image's `url`) or
`content_base64`. The response, quota and charge are the same as for generation.

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/images/edits" -s -X POST  \
 -H 'Content-Type: application/json' \
  -d '{"model":"gpt-image-2.6-sunburst","prompt":"The same fox mascot: identical fur colours, face and green backpack. New scene: it waves from a mountain top.","images":[{"content_url":"https://<your stored image>.png"}]}'
```

For a series with one character or product:

1. Settle one master image with the founder first.
2. Send that same master with every request, not the previous result: drift adds up.
3. Use `gpt-image-2.6-sunburst`, and name in the prompt what must not change.
4. Compare each result with the master before you call the series done. Small
   details can still drift. If a required detail changed, redo that image from the
   master, within the agreed number of images; otherwise tell the founder which
   image differs and how. When the subject must be identical, generate only the
   backgrounds and place one cutout of it on each.

GPT Image can ignore `size` on edits and copy the reference's shape instead. Name
the shape in the prompt too (`Wide landscape 3:2 image.`) and check the result.

A reference is sent to the image provider. Use only images the business may use.
There is no mask: describe the area to change in the prompt.

## Models

`model` is optional — omit it for the default (`gpt-image-2.6-flare`). Aliases:

- `gpt-image-2.6-flare` — default and fast model for agent image generation via CLI Proxy
- `gpt-image-2.6-sunburst` — detailed visual work via CLI Proxy
- `gemini-nano-banana-3` — Google Nano Banana 3 via Antigravity in CLI Proxy,
  also used as the automatic fallback for OpenAI image routes
- `gpt-image-2.5-flare`, `gpt-image-2.5-sunburst` — previous versions; fall back to
  the matching 2.6 variant, then Nano Banana 3
- `gpt-image-2`, `gpt-image-mini`, `gpt-image`, `dall-e-3` — compatibility aliases
  for GPT Image 2.6 Flare; `dall-e-3` does not invoke the retired DALL·E model
- `gemini-flash-image`, `gemini-3-pro-image`, `gemini-3-pro-image-preview`,
  `gemini-3.1-flash-image`, `gemini-3.1-flash-image-preview` and
  `gemini-3.1-flash-lite-image` — compatibility aliases for Nano Banana 3

Use GPT Image first. Omit `model` for Flare, or select Sunburst for detailed
visual work. `fast:true` also selects Flare. LiteLLM automatically uses Nano
Banana 3 if 2.6 fails; agents do not need to switch providers.
Select Nano Banana 3 explicitly when the founder specifically asks for it.
All requests keep the same OS account authentication and quota controls.

Both endpoints return raster images with optional `size` and `aspect_ratio`. On Nano Banana 3, `aspect_ratio` controls composition and
`size` selects a native resolution bucket when supplied. It does not expose
the providers' masks, layers, SVG/GIF, transparency or complexity controls.

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/images/generations" -s -X POST  \
 -H 'Content-Type: application/json' \
  -d '{"prompt":"a product photograph of a blue ceramic mug","model":"gpt-image-2.6-flare","size":"1536x1024","n":1}'
```

`size` is forwarded to the provider. Request `n=1..4` images; each generated
image counts against your quota. If the selected route or fallback returns fewer
images, the gateway requests only the missing images, with a bounded total call
count and deadline. OpenAI Responses may also expand batches internally.

Check `partial` and `count` against `requested_count`. If a later call fails,
the response preserves completed images and their usage costs with `partial:true`.
Keep those images and request only the missing ones. A batch served by multiple
providers leaves `effective_model` unknown rather than claiming a single provider.

`mime_type` identifies the actual returned bytes, including JPEG and WebP.
Use it instead of assuming PNG when saving base64 images. Stored image URLs use
the matching extension and content type.

List them any time with `GET /images`.

## Limits

Two quotas apply:
- **Generation** — `image-gen:generations`, 100/day. `n` > 1 charges per image.
- **Project media storage** — `image-storage:bytes`, 500 MiB cumulative across generated images, ad assets and generated videos.
  This cumulative allowance does not reset. Deleting images from your bucket
  does not automatically restore it.

A `429` means you've hit a cap. Check both:

```bash
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/me/limits?resource=image-gen" -s
OS_AGENT_NAME="<your agent name>" python3 "<installed-quickstart>/scripts/egbe-curl.py" --egbe-request "/me/limits?resource=image-storage" -s
```
