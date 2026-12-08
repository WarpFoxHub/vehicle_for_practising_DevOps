from app.password import check_password


def test_short_simple_password_is_weak():
    result = check_password("abc")
    assert result["label"] == "weak"
    assert "shorter than 8 characters" in result["reasons"]


def test_long_varied_password_is_strong():
    result = check_password("Correct-Horse-42")
    assert result == {"score": 4, "label": "strong", "reasons": []}


def test_common_password_is_weak_regardless_of_case():
    result = check_password("PassWord")
    assert result["score"] == 0
    assert result["label"] == "weak"
    assert result["reasons"] == ["is a commonly used password"]
