from __future__ import annotations

import hashlib
import hmac
from dataclasses import dataclass
from datetime import UTC, datetime
from urllib.parse import urlencode, urlparse


@dataclass(frozen=True)
class SignedRequest:
    url: str
    headers: dict[str, str]


class VolcengineSigner:
    algorithm = "HMAC-SHA256"

    def __init__(
        self,
        *,
        access_key: str,
        secret_key: str,
        region: str,
        service: str,
    ) -> None:
        self._access_key = access_key
        self._secret_key = secret_key
        self._region = region
        self._service = service

    def sign(
        self,
        *,
        method: str,
        base_url: str,
        query_params: dict[str, str],
        body: str,
        content_type: str = "application/json",
    ) -> SignedRequest:
        now = datetime.now(UTC)
        amz_date = now.strftime("%Y%m%dT%H%M%SZ")
        short_date = now.strftime("%Y%m%d")
        parsed = urlparse(base_url)
        host = parsed.netloc
        canonical_uri = parsed.path or "/"
        canonical_querystring = urlencode(sorted(query_params.items()))
        payload_hash = hashlib.sha256(body.encode("utf-8")).hexdigest()

        headers = {
            "content-type": content_type,
            "host": host,
            "x-content-sha256": payload_hash,
            "x-date": amz_date,
        }
        signed_headers = ";".join(sorted(headers.keys()))
        canonical_headers = "".join(f"{name}:{headers[name]}\n" for name in sorted(headers.keys()))
        canonical_request = "\n".join(
            [
                method.upper(),
                canonical_uri,
                canonical_querystring,
                canonical_headers,
                signed_headers,
                payload_hash,
            ]
        )

        credential_scope = f"{short_date}/{self._region}/{self._service}/request"
        string_to_sign = "\n".join(
            [
                self.algorithm,
                amz_date,
                credential_scope,
                hashlib.sha256(canonical_request.encode("utf-8")).hexdigest(),
            ]
        )
        signing_key = self._derive_signing_key(short_date)
        signature = hmac.new(
            signing_key,
            string_to_sign.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

        authorization = (
            f"{self.algorithm} "
            f"Credential={self._access_key}/{credential_scope}, "
            f"SignedHeaders={signed_headers}, "
            f"Signature={signature}"
        )
        return SignedRequest(
            url=f"{parsed.scheme}://{host}{canonical_uri}?{canonical_querystring}",
            headers={
                "Content-Type": content_type,
                "Host": host,
                "X-Content-Sha256": payload_hash,
                "X-Date": amz_date,
                "Authorization": authorization,
            },
        )

    def _derive_signing_key(self, short_date: str) -> bytes:
        k_date = hmac.new(self._secret_key.encode("utf-8"), short_date.encode("utf-8"), hashlib.sha256).digest()
        k_region = hmac.new(k_date, self._region.encode("utf-8"), hashlib.sha256).digest()
        k_service = hmac.new(k_region, self._service.encode("utf-8"), hashlib.sha256).digest()
        return hmac.new(k_service, b"request", hashlib.sha256).digest()
