# Decisions

## Track 3 (Spatial) - Notes
- **`relation_between` label fallback (`4e1fb7c`):** Added label-or-ID matching so `run_demos.py`'s `relation_between("cup", "saucer")` returns both `next_to` directions (`cup_A`, `saucer_A`) after observations 0-9 while preserving minted-ID precision.
- **Contradiction & reachability (`demo_5_contradiction.json`, `demo_6_queries.json`):** `R5 -> E` transitions from `open` to `blocked` while preserving history; `R0`-`R5` stay reachable and `route_R0_to_R4` is `["R0", "R1", "R2", "R4"]`.
- **`color_matching` ablation:** Across all 23 observations in `observations.jsonl`, `color_matching=True` and `color_matching=False` yield the same split (`cup_A` missing in `R4` at step 7, `cup_B` known in `R3` at step 19, `last_seen("cup", color="red")` -> `cup_B`), showing the split is spatial/room-driven rather than color-driven.
