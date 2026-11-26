from portal.infrastructure.security.password_hasher import Pbkdf2PasswordHasher
from portal.infrastructure.security.token_signer import TokenSigner


class TestPasswordHasher:
    hasher = Pbkdf2PasswordHasher(iterations=1_000)

    def test_hash_is_salted_and_verifiable(self):
        first, second = self.hasher.hash("senha123"), self.hasher.hash("senha123")

        assert first != second
        assert self.hasher.verify("senha123", first)
        assert not self.hasher.verify("outra123", first)

    def test_rejects_malformed_hash(self):
        assert not self.hasher.verify("senha123", "qualquer-coisa")


class TestTokenSigner:
    def test_valid_token_returns_user_id(self):
        signer = TokenSigner("segredo", max_age_seconds=60)
        assert signer.verify(signer.sign(42)) == 42

    def test_tampered_token_is_rejected(self):
        signer = TokenSigner("segredo", max_age_seconds=60)
        payload, _, signature = signer.sign(42).partition(".")
        assert signer.verify(f"{payload}x.{signature}") is None
        assert signer.verify("lixo") is None

    def test_token_signed_with_other_key_is_rejected(self):
        token = TokenSigner("outra-chave", 60).sign(42)
        assert TokenSigner("segredo", 60).verify(token) is None

    def test_expired_token_is_rejected(self):
        clock = {"now": 1_000.0}
        signer = TokenSigner("segredo", max_age_seconds=60, time_source=lambda: clock["now"])
        token = signer.sign(42)

        clock["now"] += 61
        assert signer.verify(token) is None
