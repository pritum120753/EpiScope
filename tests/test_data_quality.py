import ast
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_pipeline_declares_twelve_named_quality_rules():
    source = (ROOT / "pipeline" / "run_pipeline.py").read_text(encoding="utf-8")
    tree = ast.parse(source)

    rule_dicts = [
        node for node in ast.walk(tree)
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "dq_rules"
                for target in node.targets)
        and isinstance(node.value, ast.Dict)
    ]

    assert len(rule_dicts) == 1
    keys = [key.value for key in rule_dicts[0].value.keys if isinstance(key, ast.Constant)]
    assert len(keys) == 12
    assert len(keys) == len(set(keys))


def test_pipeline_writes_invalid_records_to_quarantine():
    source = (ROOT / "pipeline" / "run_pipeline.py").read_text(encoding="utf-8")
    assert 'quarantine_path = os.path.join(' in source
    assert '"quarantine"' in source
    assert 'quarantine.write.mode("append").parquet' in source


def test_demo_data_notice_discloses_synthetic_static_artifacts():
    notice = (ROOT / "data" / "analytics" / "DEMO_DATA_NOTICE.md").read_text(encoding="utf-8").lower()
    assert "synthetic" in notice
    assert "precomputed" in notice
    assert "not" in notice and "live public-health" in notice
