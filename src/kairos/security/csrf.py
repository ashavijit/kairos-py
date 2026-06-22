from __future__ import annotations

import hmac
import secrets

from kairos.security.encryption import SecretSigner


class CsrfTokenManager:
    """CSRF token generator and verifier.

    Version: 0.1.0.
    """

    def __init__(self, secret: str) -> None:
        """Create a CSRF token manager.

        Version: 0.1.0.
        """

        self._signer = SecretSigner(secret)

    def generate(self, session_id: str) -> str:
        """Generate a CSRF token for a session id.

        Version: 0.1.0.
        """

        nonce = secrets.token_urlsafe(16)
        return self._signer.sign(f"{session_id}:{nonce}")

    def verify(self, session_id: str, token: str) -> bool:
        """Verify a CSRF token for a session id.

        Version: 0.1.0.
        """

        value = self._signer.unsign(token)
        if value is None:
            return False
        token_session_id, separator, _ = value.partition(":")
        return bool(separator) and hmac.compare_digest(token_session_id, session_id)
