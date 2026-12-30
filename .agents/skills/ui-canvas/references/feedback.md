# Handling `await` results

Payloads and required handling for step 3 of [SKILL.md](../SKILL.md).

### 3. Handle what comes back

`await` prints JSON when the human acts. Items:

```json
{ "kind": "chat", "text": "change this to dark gray in the brand colors",
  "anchor": { "selector": "#pricing-card", "tag": "article", "snippet": "Most popular Team plan…", "size": { "width": 720, "height": 388 } },
  "pendingEdits": ["resized img.art to 220px wide, 220px tall (was 260×260)", "removed button.btn.secondary"] }
```

- `chat` is a request. `anchor` is the element the human had selected when
  they sent it; `pendingEdits` summarizes hand edits they have made that are
  **not yet in your file**. Make the requested change in the mockup file.
  The preview reloads within a second and re-applies their pending edits on
  top, so do **not** bake `pendingEdits` into the file yourself: they are
  context, and doubling them up would misplace things. Answer in the canvas
  and keep listening with one command:

  ```bash
  ecc-ui-canvas await <file> --reply "Background is now var(--gray-800) from the brand tokens."
  ```

  Speed matters here. Run `ecc-ui-canvas typing <file> --state thinking`
  the moment you start, edit the file, then reply. Under two seconds from
  request to repaint is the target for a one-property change.

```json
{ "id": "fb-123", "kind": "edits", "editCount": 3, "edits": [ { "kind": "resize", "selector": "img.art", "width": 220, "height": 220, "before": { "width": 260, "height": 260 } } ],
  "viewport": { "preset": "mobile", "width": 393, "height": 852 },
  "exportPath": "/abs/.claude/previews/pricing-card.apply-mf3k2x-9a1c.edited.html", "editsPath": "/abs/.claude/previews/pricing-card.apply-mf3k2x-9a1c.edits.json" }
```

- `edits` means the human clicked **Apply to file**: they want their hand
  edits written into the mockup now. Replace the mockup file with the
  contents of `exportPath` (it is the full DOM they are looking at, with
  their inline-style changes), tidy it into real CSS if it is messy, keep it
  self-contained, and reply. Each Apply writes its own
  `<name>.apply-<batch>.*` pair, so a queued earlier batch keeps its own
  snapshot. The canvas keeps showing submitted edits until it recognizes the
  exact exported snapshot or you explicitly acknowledge the incorporated batch.
  After incorporating a batch, acknowledge its feedback ID with
  `ecc-ui-canvas await <file> --ack fb-123 --reply "Applied the requested changes."`.
  Multiple IDs may be comma-separated. Do not acknowledge a queued batch while
  answering an earlier chat. Exact copies of exported snapshots are recognized
  automatically; an unrelated file save is not acknowledgment. If a submitted
  batch no longer matches the file, resolve it before applying more changes.

```json
{ "kind": "finish", "editCount": 5, "edits": [ "…" ], "viewport": { "preset": "desktop", "width": 1412, "height": 806 },
  "exportPath": "…/pricing-card.edited.html", "editsPath": "…/pricing-card.edits.json" }
```

- `finish` means the human clicked **Save and Finish**. The session is over
  (`sessionEnded: true`). Read `exportPath`, diff it against your original
  mockup, read `editsPath` for the intent behind each change, and reproduce
  that exact look in the real component with full functionality: real
  tokens, responsive rules, accessible markup, the project's framework.
  Then commit per the repo's rules and report in chat. Do not reopen the
  canvas.

Edit kinds you will see in `edits`: `text` (before/after, plus `htmlAfter`
when inline markup was kept), `resize` (border-box px), `move` (from/to
parent selector and index), `nudge` (dx/dy px offsets the human applied by
dragging with Alt or arrow keys; translate to margin or alignment, not
`position: relative`), `remove`, and `style` (`property`, computed `before`,
`after`; `after: null` means they deleted the property, so border → none,
box-shadow → none, padding → 0). An edit flagged `stale: true` could not be
re-applied after one of your reloads; ask about it rather than guessing.
