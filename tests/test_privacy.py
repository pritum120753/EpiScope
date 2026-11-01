import hashlib

def test_hash_changes_identifier():
    raw="synthetic-patient-1"; salt="test-salt"
    h=hashlib.sha256((raw+salt).encode()).hexdigest()
    assert h != raw
    assert len(h)==64

def test_small_cell_suppression_rule():
    def suppress(n): return None if 1 <= n <= 4 else n
    assert suppress(3) is None
    assert suppress(5)==5
    assert suppress(0)==0
