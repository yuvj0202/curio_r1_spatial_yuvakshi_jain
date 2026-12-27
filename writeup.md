\# Track 3 Spatial Writeup: `WorldModel`



\## Design

Built `WorldModel` in `round1/track3\_spatial/starter/world\_model.py` around a room-connectivity graph, doorway state history (`open`, `blocked`, `unknown`), `to\_world\_xy()`, persistent ID minting across rooms, missing/re-sighted object tracking, and spatial queries. Added a label-or-ID fallback in `relation\_between` so raw category queries (`"cup"`, `"saucer"`) resolve against minted IDs (`"cup\_A"`, `"saucer\_A"`). At the repo root, verified `curio\_env` imports via `PYTHONPATH` and updated `curio\_env/render.py` (`crop\_evidence`) to clamp and crop `\[x, y, w, h]` bounding boxes with a full-frame fallback.



\## Results

All 8 replay demos in `round1/track3\_spatial/starter/run\_demos.py` pass (`\[ok]`), regenerating `demo\_1\_map\_first\_10.json` through `demo\_7\_promising\_unexplored.json` (including non-empty `demo\_2\_relation.json` and `demo\_5\_contradiction.json`). `tests/test\_spatial\_world\_model.py` verifies the 23-line `observations.jsonl` stream, demo output files, `curio\_env` import, and demo runner exit status.



\## Ablation

Comparing `color\_matching=True` vs. `color\_matching=False` across `observations.jsonl` produced identical object splits (`cup\_A` missing in `R4`, `cup\_B` in `R3`), indicating that room and spatial context—rather than color alone—governed object separation in this trace.



\## Three Failures

1\. \*\*`relation\_between` empty results:\*\* Direct ID-only lookup missed raw category strings passed by `run\_demos.py`; fixed with label-or-ID fallback.

2\. \*\*Evidence cropping \& simulator boxes:\*\* `crop\_evidence()` previously saved uncropped `720x360` panoramas, and `CurioEnv.\_detections()` still leaves `boxes = {}` empty during live `TAKE\_PICTURE` calls.

3\. \*\*PowerShell \& log hygiene:\*\* Early multi-line pastes triggered `>>` parser errors, an HTTPS push hit a `Broken pipe`, and the initial `agent/logs/gemini\_session\_1.txt` commit (`259baa3`) recorded `0` bytes.



\## What Next

\- Add confidence gating and `mug` -> `cup` normalization for `FakeVision(noise="noisy")` robustness tests.

\- Populate `boxes` in a local `CurioEnv` runner smoke test to exercise `crop\_evidence()` end-to-end.

\- Attach the final redacted session log and 5-10 minute walkthrough recording link in `agent/SETUP.md` and `README.md`.

