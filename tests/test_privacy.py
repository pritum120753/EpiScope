import hashlib


def test_hash_changes_identifier():
    raw = "synthetic-patient-1"
    salt = "test-salt"
    hashed = hashlib.sha256((raw + salt).encode()).hexdigest()

    assert hashed != raw
    assert len(hashed) == 64


def test_small_cell_suppression_rule():
    def suppress(count):
        return None if 1 <= count <= 4 else count

    assert suppress(3) is None
    assert suppress(5) == 5
    assert suppress(0) == 0
