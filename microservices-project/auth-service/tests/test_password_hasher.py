from services.password_hasher import PasswordHasher


def test_hash_does_not_store_plaintext():
    hasher = PasswordHasher()

    encoded = hasher.hash("123456")

    assert encoded != "123456"
    assert encoded.startswith("pbkdf2_sha256$")


def test_hash_generates_different_salts():
    hasher = PasswordHasher()

    first = hasher.hash("123456")
    second = hasher.hash("123456")

    assert first != second


def test_verify_accepts_original_password():
    hasher = PasswordHasher()
    encoded = hasher.hash("123456")

    assert hasher.verify("123456", encoded) is True


def test_verify_rejects_wrong_password():
    hasher = PasswordHasher()
    encoded = hasher.hash("123456")

    assert hasher.verify("incorrecta", encoded) is False


def test_verify_rejects_malformed_hash():
    hasher = PasswordHasher()

    assert hasher.verify("123456", "hash-invalido") is False
