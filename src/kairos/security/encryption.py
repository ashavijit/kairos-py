from __future__ import annotations

import base64
import hashlib
import hmac


class SecretSigner:
    """HMAC value signer.

    Version: 0.1.0.
    """

    def __init__(self, secret: str) -> None:
        """Create a signer.

        Version: 0.1.0.
        """

        self._secret = secret.encode()

    def sign(self, value: str) -> str:
        """Sign a value.

        Version: 0.1.0.
        """

        signature = hmac.new(self._secret, value.encode(), hashlib.sha256).digest()
        encoded = base64.urlsafe_b64encode(signature).decode().rstrip("=")
        return f"{value}.{encoded}"

    def unsign(self, signed_value: str) -> str | None:
        """Return the original value if the signature is valid.

        Version: 0.1.0.
        """

        value, separator, signature = signed_value.rpartition(".")
        if not separator:
            return None
        expected = self.sign(value).rpartition(".")[2]
        if not hmac.compare_digest(signature, expected):
            return None
        return value
