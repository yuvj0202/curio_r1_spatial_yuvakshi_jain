# Decisions

## How to resolve object references in `relation_between`
- Chose: label-or-ID fallback matching raw category labels (such as `"cup"` or `"saucer"`) against minted persistent IDs (such as `"cup_A"` or `"saucer_A"`).
- Why: `run_demos.py` queries raw category labels in `demo_2_relation.json`, so direct ID-only lookup left relation outputs empty.
- Considered and rejected: changing the demo query strings in `run_demos.py`, because the starter harness defines the expected interface contract.

## How to key persistent object identities across rooms
- Chose: room-and-spatial-driven ID minting with a documented `color_matching` ablation.
- Why: an ablation across `observations.jsonl` comparing `color_matching=True` vs. `color_matching=False` produced identical object splits (`cup_A` missing in `R4`, `cup_B` in `R3`), indicating separation is governed by room/spatial context rather than color alone.
- Considered and rejected: relying on per-room detector IDs (`d0`, `d1`, ...), because `CurioEnv` re-indexes them per location and occluded items lack attributes until inspected.

## How to track doorway and room connectivity
- Chose: a room graph with doorway history (`open`, `blocked`, `unknown`) and explicit contradiction records (`R5 -> E`).
- Why: dynamic layout events can move objects or change door state after first visit, so prior states must remain auditable instead of silently overwritten.
- Considered and rejected: treating `pose` coordinates as exact identity keys, because Gaussian `odometry_noise` makes room topology more reliable.

## Whether to crop bounding boxes in `curio_env/render.py`
- Chose: clamp and crop `[x, y, w, h]` in `crop_evidence()` with a full-frame fallback when `bbox` is missing or degenerate.
- Why: the starter helper saved the full `720x360` panorama regardless of `bbox`; smoke testing confirmed exact cropping (`(12, 12)` on a sample cup).
- Considered and rejected: mutating `CurioEnv._detections()` to fabricate boxes inside the simulator core, keeping the starter simulator changes minimal.