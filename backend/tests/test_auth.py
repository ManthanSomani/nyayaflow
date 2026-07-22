from app.auth import hash_secret, verify_secret


def test_secret_round_trip():
    salt, hashed = hash_secret("9999999999")
    assert verify_secret("9999999999", salt, hashed)


def test_wrong_secret_fails():
    salt, hashed = hash_secret("9999999999")
    assert not verify_secret("1111111111", salt, hashed)
