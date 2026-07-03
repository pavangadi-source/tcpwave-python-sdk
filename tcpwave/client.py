"""
TCPWave REST client.

The TCPWave IPAM (TIMS) exposes 2,200+ documented REST operations under
/tims/rest. This client handles authentication (session token or mutual-TLS
client certificate), retries, and error mapping — and gives you both:

  * typed convenience modules (client.subnets, client.objects, client.zones,
    client.records, client.scopes) for the workflows every automation needs
  * raw access (client.get / client.post / client.put) to every endpoint,
    exactly as documented in your appliance's Swagger UI

Authentication
--------------
Token:        TcpwaveClient("https://ipam.example.com", token="...")
Client cert:  TcpwaveClient("https://ipam.example.com",
                            cert=("/path/client.crt", "/path/client.key"))

The token header name defaults to ``TIMS_SESSION_TOKEN`` and can be overridden
with ``token_header=`` if your appliance is configured differently.
"""
from __future__ import annotations

import time
from typing import Any, Optional, Tuple

import requests


class TcpwaveError(RuntimeError):
    """Raised when the TCPWave API returns an error response."""

    def __init__(self, status: int, message: str, payload: Any = None):
        super().__init__(f"HTTP {status}: {message}")
        self.status = status
        self.payload = payload


class TcpwaveClient:
    def __init__(
        self,
        base_url: str,
        token: Optional[str] = None,
        cert: Optional[Tuple[str, str]] = None,
        verify: bool | str = True,
        timeout: float = 30.0,
        retries: int = 2,
        token_header: str = "TIMS_SESSION_TOKEN",
    ):
        if not token and not cert:
            raise ValueError("Provide a session token or a client-certificate pair")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.retries = retries
        self._s = requests.Session()
        self._s.verify = verify
        if cert:
            self._s.cert = cert
        if token:
            self._s.headers[token_header] = token
        self._s.headers["Accept"] = "application/json"

        # convenience modules
        from . import resources

        self.networks = resources.Networks(self)
        self.subnets = resources.Subnets(self)
        self.objects = resources.Objects(self)
        self.zones = resources.Zones(self)
        self.records = resources.Records(self)
        self.scopes = resources.Scopes(self)

    # ---- low-level -------------------------------------------------------
    def request(self, method: str, path: str, **kw) -> Any:
        url = f"{self.base_url}/tims/rest/{path.lstrip('/')}"
        last: Optional[Exception] = None
        for attempt in range(self.retries + 1):
            try:
                r = self._s.request(method, url, timeout=self.timeout, **kw)
                if r.status_code >= 400:
                    raise TcpwaveError(r.status_code, r.text[:500], _safe_json(r))
                return _safe_json(r)
            except (requests.ConnectionError, requests.Timeout) as e:
                last = e
                if attempt < self.retries:
                    time.sleep(0.5 * (attempt + 1))
        raise TcpwaveError(0, f"connection failed: {last}")

    def get(self, path: str, params: dict | None = None) -> Any:
        return self.request("GET", path, params=params)

    def post(self, path: str, json: Any = None, params: dict | None = None) -> Any:
        return self.request("POST", path, json=json, params=params)

    def put(self, path: str, json: Any = None) -> Any:
        return self.request("PUT", path, json=json)


def _safe_json(r: requests.Response) -> Any:
    try:
        return r.json()
    except ValueError:
        return r.text
