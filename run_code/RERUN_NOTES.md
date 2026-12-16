# Notes for any re-run of the lake world (or a similar project)
Started Tue 10th Nov 2026 during run 1. Add to this list as things come up.

## 1. Zoom-out option for the viewer (Greg's own view only, NOT the default for the public)
Why: the viewer's camera frames the residents automatically, so there is no zoom control, and on a normal screen the whole island is not always visible.
What was done (Tue 10th Nov 2026, 18:01, no restart needed; the run was not touched):
- File: world/renderer/dist/renderer.bundle.js
- Backup of the original: world/renderer/dist/renderer.bundle.before_zoom.js.bak
- Changed the one line  Math.max(26, spread * 1.5 + 14)  so it is multiplied by a zoom number read from the address after the # (for example #zoom=1.8). The number is limited to between 1 and 3. With no tag the view is exactly as before.
- Use: open lake.aibigbrotherchat.com/#zoom=1.8 (bigger number zooms out further). Bookmark it.
- Greg's decision (18:05): keep it just for himself, do not turn it on for everyone watching. Add the same option to any re-run or similar project from the start.
- If the bundle is ever rebuilt from world/renderer/src/index.js, the same change must be made in src/index.js too (search for Math.max(26, spread * 1.5 + 14)), or it will be lost.
