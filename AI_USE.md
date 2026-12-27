# AI use

| agent and model | what you used it for | which files / parts |
| --- | --- | --- |
| Gemini (chat assistant) | Drafting `WorldModel` structure, debugging `relation_between` label lookups, reviewing `curio_env` (`env.py`, `render.py`, `vision.py`), planning the `color_matching` ablation, and drafting docs/PowerShell workflows | `round1/track3_spatial/starter/world_model.py`, `DECISIONS.md`, `DEVLOG.md`, `agent/SETUP.md`, `curio_env/render.py` |

## How you split the work before handing it to the agent
I kept execution, verification, and Git operations local in Windows PowerShell with Python 3.13.14, using Gemini for design review, targeted patches, and documentation drafts. After each suggestion, I ran `python starter\run_demos.py` to verify all 8 demos (`[ok]`), checked `git status` / `git diff`, and inspected `curio_env` imports and outputs firsthand.

## One thing the agent got wrong, and how you caught it
An early multi-line PowerShell setup block broke when pasted directly into the terminal (causing parser errors and an unclosed `>>` here-string), and a later `agent/logs/gemini_session_1.txt` commit landed with `0 insertions(+), 0 deletions(-)`. I caught both from PowerShell/Git output—canceling with `Ctrl + C`, switching to Notepad for file edits, and checking file lengths before amending/pushing.

## One part you wrote or rewrote fully yourself, and why
I verified and finalized the `curio_env` package import path (`PYTHONPATH` / repo-root resolution), ran the `color_matching=True` vs. `color_matching=False` ablation and smoke tests directly, and curated/redacted the final repository state and session logs so only intentional changes reached `origin/main` (`yuvj0202/curio_r1_spatial_yuvakshi_jain`).

## If you used a mock instead of a real model (Decision track), say which behaviour you tested without one
Not applicable for Track 3 (Spatial); on the vision side, `FakeVision` (`noise="clean"` and `noise="noisy"`) stood in for a GPU detector to test confidence jitter, `cup` → `mug` label swaps, low-confidence false positives, and `crop_evidence` bounding-box cropping.