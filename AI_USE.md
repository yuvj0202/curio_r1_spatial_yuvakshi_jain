# AI Use Disclosure

## Tools Used
- Gemini (chat assistant)

## How AI Was Used
- **Debugging & Troubleshooting:** Diagnosed why `outputs/demo_2_relation.json` returned an empty list (`run_demos.py` queries raw labels `"cup"` / `"saucer"` while `WorldModel` stores relations under minted IDs `cup_A` / `saucer_A`), and fixed the `TabError` / `IndentationError` introduced while editing `relation_between` in `starter/world_model.py`.
- **Verification & Ablation:** Helped write a short temporary Python script to run the `color_matching=True` vs `color_matching=False` ablation across all 23 observations in `observations.jsonl`, confirming the `cup_A` (`R4`) vs `cup_B` (`R3`) split is spatial/room-driven rather than color-driven.
- **Git & Workflow:** Provided PowerShell commands for inspecting demo JSON outputs, patching `relation_between` cleanly via AST check, removing stray temporary files / `__pycache__` artifacts, organizing commits (`9c05d38`, `4e1fb7c`, `5b3c52b`), updating `DECISIONS.md`, and running a fresh-clone verification of `python starter/run_demos.py`.

## Verification & Ownership
- Every code change was compiled (`py_compile`), run locally through `starter/run_demos.py`, and re-verified in a fresh temporary Git clone (all 8 demos passing).
- All outputs (`demo_2_relation.json`, `demo_5_contradiction.json`, `demo_6_queries.json`, `demo_7_promising_unexplored.json`), commit history, and design decisions recorded in `DECISIONS.md` were reviewed and confirmed locally.
