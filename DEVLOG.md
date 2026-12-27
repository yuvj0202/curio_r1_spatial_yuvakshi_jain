# Development log

## 2026-12-21
- Did: Built `WorldModel` in `round1/track3_spatial/starter/world_model.py` with room graphs, doorway history, persistent ID minting, and reasoning queries.
- Broke / got stuck on: `relation_between` queries returned empty results when `run_demos.py` passed raw category labels (`"cup"`, `"saucer"`) instead of minted IDs (`"cup_A"`, `"saucer_A"`).
- Next: Add label-or-ID fallback in `relation_between` and re-run all 8 demos.

## 2026-12-24
- Did: Added the `relation_between` fallback, regenerated all 8 demo outputs (`[ok]`), and ran the `color_matching=True` vs. `color_matching=False` ablation across `observations.jsonl`.
- Broke / got stuck on: Early multi-line PowerShell paste attempts hit parser errors and an unclosed `>>` here-string; an HTTPS push also hit a `Broken pipe` before retrying.
- Next: Commit core docs (`DECISIONS.md`, `AI_USE.md`, `agent/SETUP.md`) and push to `origin/main`.

## 2026-12-26
- Did: Verified `curio_env` imports from the repo root (`PYTHONPATH` / `sys.path`), clamped and cropped bounding boxes in `curio_env/render.py` (`crop_evidence()` smoke-tested at `(12, 12)`), and added `agent/SETUP.md` (`035c296`).
- Broke / got stuck on: Initial `agent/logs/gemini_session_1.txt` commit (`259baa3`) landed with `0 insertions(+), 0 deletions(-)` (empty file); `CurioEnv._detections()` still leaves `boxes = {}` empty for live `TAKE_PICTURE` calls.
- Next: Finalize `AI_USE.md` and `DECISIONS.md`, then populate and redact `agent/logs/gemini_session_1.txt`.

## 2026-12-27
- Did: Finalized and pushed `AI_USE.md` (`9fdbe87`) and `DECISIONS.md` (`47dcdad`) to `origin/main` (`yuvj0202/curio_r1_spatial_yuvakshi_jain`).
- Broke / got stuck on: `agent/logs/gemini_session_1.txt` still needs its redacted transcript pasted and amended, and the walkthrough recording link is still pending.
- Next: Populate/redact `agent/logs/gemini_session_1.txt`, record and upload the 5–10 minute walkthrough, link it in `agent/SETUP.md`, and push before the December 28, 2026 deadline.