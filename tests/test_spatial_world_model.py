import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRACK3 = ROOT / "round1" / "track3_spatial"


def test_observations_exist_and_parse():
    obs_path = TRACK3 / "observations.jsonl"
    assert obs_path.exists(), "Missing observations.jsonl"
    rows = [json.loads(line) for line in obs_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert len(rows) == 23, f"Expected 23 observations, got {len(rows)}"


def test_demo_outputs_all_ok():
    out_dir = TRACK3 / "outputs"
    expected = [
        "demo_1_map_first_10.json",
        "demo_1b_unverified_after_10.json",
        "demo_2_relation.json",
        "demo_3_connection.json",
        "demo_4_new_room.json",
        "demo_5_contradiction.json",
        "demo_6_queries.json",
        "demo_7_promising_unexplored.json",
    ]
    for name in expected:
        p = out_dir / name
        assert p.exists(), f"Missing {name}"
        data = json.loads(p.read_text(encoding="utf-8"))
        status = data.get("status") if isinstance(data, dict) else None
        if status is not None:
            assert status == "ok", f"{name} status was {status}"


def test_curio_env_import_and_crop():
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    import curio_env  # noqa: F401
    from curio_env.render import crop_evidence
    assert callable(crop_evidence)


if __name__ == "__main__":
    test_observations_exist_and_parse()
    test_demo_outputs_all_ok()
    test_curio_env_import_and_crop()
    proc = subprocess.run(
        [sys.executable, "starter/run_demos.py"],
        cwd=TRACK3,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "[             ok]" in proc.stdout
    print("ALL TRACK 3 CHECKS PASSED")