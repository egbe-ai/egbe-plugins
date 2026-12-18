# HTML To PNG Pipeline

Use this when an ad image is best made as HTML, for example for exact prices,
interface or typography. It is one way to make an image, not the default; see
[creative guidance](creative-guidance.md). There are two ways to render the same HTML:

- **Egbe render**: works without a terminal or local browser, including through
  the Egbe connector (`egbe_write`). The PNG is stored as an uploaded creative
  and the response carries its CDN URL. Each render uses one `ad-assets:uploads`
  allowance, the same as an upload.
- **Local capture**: a workspace with Chrome/Chromium renders with the bundled
  script. Use it to iterate on a draft without spending uploads, then upload the
  final PNG.

## Egbe Render

Send the completed HTML document as a JSON string:

```bash
POST $OS_URL/tools/render/html
{"html":"<!doctype html>...","width":1080,"height":1350}
```

Optional `device_scale` (integer 1-3, default 1) multiplies both pixel
dimensions; keep it at 1 when `width` and `height` are already the final size. OS `response.data` is the
upload shape plus the PNG's pixel size:
`{"url":"https://<cdn>/<key>","key":"<key>","size_bytes":12345,"content_type":"image/png","width":1080,"height":1350,"device_scale":1}`.
`response.data.url` is already a hosted creative: use it as Reddit `media_url`
directly, or as `source_url` where another upload asks for one. Do not upload it
again.

The page renders in an isolated browser at exactly `width` x `height` CSS
pixels, without scrolling:

- JavaScript does not run and nothing is fetched. Inline every stylesheet and
  embed images and fonts as `data:` URIs; links to web fonts or image URLs
  render as missing.
- HTML is limited to 5 MiB, each side to 4096 px and the PNG to 10 MiB; a render
  must finish within 20 seconds.
- Through the Egbe connector one message carries at most 1 MiB, so the whole
  request, the HTML with every inlined image and font, has to fit in it. Inline
  a smaller or more compressed image (for a 1080 px canvas, a JPEG no wider than
  1080 px), or use local capture. A photo or screenshot that needs nothing added
  needs no HTML: [upload](#upload) it directly.
- `422` means the request was out of bounds. `408` means the page was too slow:
  simplify it. `429` means the upload allowance is used up. `503` means rendering
  is unavailable: retry later or use local capture.

## Local Capture

Render a completed HTML file with the bundled local capture script:

```bash
scripts/capture-ad.sh <html-file> <png-file> 1080 1350 --keep-html
```

Always pass `--keep-html`. Without it the script deletes the HTML file after a
successful capture, and that file is the ad's only source for later changes.

The script:

- finds a Chrome/Chromium binary on Linux or macOS (Chrome, Chromium, Canary,
  Edge or Brave app bundles), or uses `CHROME_PATH` when set to an executable;
- captures the exact requested dimensions;
- validates the PNG dimensions with `file`;
- fails non-zero when output size does not match;
- removes the input HTML after a successful capture unless `--keep-html` is given.

If the runtime has no usable Chrome/Chromium binary, the script lists every
location it searched. Set `CHROME_PATH` to an installed browser executable, or
use Egbe render.

## Source HTML

Write the HTML for this ad, using the product's own brand and material. Set the
page to the exact size of the [chosen format](creative-guidance.md#image-formats)
and pass the same `width` and `height` to the render or the capture script. Do not
use full-page screenshots. Escape inserted content. Save the HTML under the campaign
artifact directory when the workspace has one; through the connector, keep the
exact HTML you sent.

## QA

Confirm the dimensions (`file <png-file>` locally, `response.data.width` and
`height` for Egbe render), then open the PNG or its URL and follow
[Check the export](creative-guidance.md#check-the-export). If it fails, fix the
HTML and render again; do not use the failed URL.

## Upload

A local PNG is uploaded only after QA passes:

```bash
POST $OS_URL/tools/ad-assets/upload
```

See [API reference](../runtime/api-reference.md#asset-upload) for multipart fields,
the JSON forms and upload sessions for the Egbe connector, and response shape. Use the
returned CDN URL for Reddit image post creation. Do not host ad creatives from the
product app or arbitrary public URLs.

## If Rendering Is Unavailable

If neither Egbe render nor local capture works, report that rendering is blocked
and preserve the source HTML. Unrendered HTML is not an uploadable image; offer
another image source, and do not silently substitute a text-only post.
