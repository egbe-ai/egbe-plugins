---
name: egbe-os-printful
description: Connect a merchant's Printful store, get shipping rates, prepare and explicitly confirm fulfillment, and view shipment tracking.
metadata:
  egbe-when: "Use when the founder asks to fulfill physical orders through their Printful store."
  egbe-visible: "true"
  egbe-title: "Printful"
  egbe-description: "Get shipping rates, prepare print-on-demand orders and track fulfillment from the founder's Printful store."
  egbe-category: "Payments & accounts"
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


# Printful fulfillment

Use the business's Egbe OS authorization. Send one request per tool call. Use `egbe_read` and `egbe_write` with the intended `business` in MCP, or `https://egbe.dev` with the business API key. Keep Printful tokens, customer addresses and private artwork URLs out of chat, logs and project notes.

## Connect a store

1. Read `GET /printful/connection` for `available`, `connected`, `store_id` and `manage_url`.
2. The business owner opens `manage_url` or goes to **Business settings → Integrations** in Dashboard. They continue to Printful, choose their store and grant order access. Read the connection again after they return. The owner disconnects from the same section. This stops access from Egbe and leaves Printful orders in place. If the owner also wants to remove the app's grant at Printful, use the application's authorized removal path in Printful.

## Prepare and submit an order

1. `GET /printful/catalog` lists Printful products. `GET /printful/catalog?product_id=<id>` shows variants, file placement types and options. `GET /printful/catalog?variant_id=<id>` shows a variant. Use the variant ID when quoting or drafting.
2. `POST /printful/quotes` takes a `recipient` with `country_code` and available address fields, and `items` containing `variant_id` and `quantity`. For US, AU and CA also provide `state_code`. You can include a three-letter `currency`. Use the selected rate ID for `shipping`. Prices and availability can change before fulfillment.
3. `POST /printful/orders` takes `shipping`, a `recipient` (include `name`, `address1`, `city`, `country_code` and applicable `zip`, `state_code`, `address2`, `company`, `email` and `phone`), and `items` with `variant_id`, `quantity` and `files`. Each file has a `type` from the catalog and an HTTPS `url` for the intended version of the artwork. Use a new URL when the artwork changes. Supply a stable `Idempotency-Key` for this checkout, or pass `idempotency_key` in `egbe_write`. Keep that key on retries and use a distinct key for a new checkout. Creating the draft does not pay Printful.
4. Read `GET /printful/orders/<order_id>` using the returned OS order ID. Wait for the `confirmation` preview with `total` and `currency`. Use the `review_url` to let the business owner review and approve that charge in Dashboard. After a fresh read shows `confirmation.approved: true`, send `POST /printful/orders/<order_id>/confirm` with no body. This is the separate action that charges the owner's Printful store. A changed draft or a new connection requires current owner approval.
5. To track fulfillment, poll `GET /printful/orders/<order_id>` for the provider order `status` and each shipment's tracking fields. Stop when fulfilled or canceled. If the provider returns `429`, wait at least `data.retry_after_seconds` when present. Increase the polling interval on repeated rate limits or service failures.

Treat `draft_write: unknown` as pending readback. Read the same order ID, or recover the draft with the same idempotency key and payload. The key stays bound to its original store if the project switches stores. For `submission: unknown` or `dispatching`, read the order again to reconcile status. A draft can still appear after Printful accepted the request. Do not send a new order or charge to work around an uncertain submission. Reconnect from the owner page after an invalid or revoked grant. If a freshly read draft has changed, verify it and obtain explicit authority for the updated purchase.

This capability manages fulfillment in the merchant's Printful store. It does not create a checkout or collect payment from the end customer.
