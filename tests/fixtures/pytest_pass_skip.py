import pytest

def test_pass():
    assert 2 + 2 == 4

@pytest.mark.skip(reason="Synthetic optional service disabled")
def test_skip():
    pass
