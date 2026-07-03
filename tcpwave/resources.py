"""
Typed convenience wrappers over the most-used TCPWave REST endpoints.

Endpoint paths are taken from the product's generated OpenAPI document
(2,200+ operations). Payload fields follow your appliance's Swagger UI —
each method accepts extra keyword arguments that are passed through
verbatim, so nothing in the API is out of reach.
"""
from __future__ import annotations

from typing import Any


class _Base:
    def __init__(self, client):
        self._c = client


class Networks(_Base):
    def list(self, **params) -> Any:
        return self._c.get("hierarchy/network/list", params=params)

    def next_free(self, **payload) -> Any:
        """Allocate the next free network from the hierarchy (atomic)."""
        return self._c.post("hierarchy/next_free/network", json=payload)


class Subnets(_Base):
    def create(self, address: str, mask: int, organization_name: str, **fields) -> Any:
        """Create a subnet (PUT /tims/rest/v2/subnet)."""
        body = {"address": address, "mask": mask,
                "organization_name": organization_name, **fields}
        return self._c.put("v2/subnet", json=body)

    def page(self, **params) -> Any:
        return self._c.get("importcloud/subnet/page", params=params)


class Objects(_Base):
    def create(self, address: str, name: str, subnet_address: str,
               organization_name: str, **fields) -> Any:
        """Create an IPAM object — a tracked IP with a name (PUT /tims/rest/v2/object)."""
        body = {"address": address, "name": name, "subnet_address": subnet_address,
                "organization_name": organization_name, **fields}
        return self._c.put("v2/object", json=body)


class Zones(_Base):
    def force_sync(self, **payload) -> Any:
        """Push the zone to its serving appliances now."""
        return self._c.post("zone/autoForceSync", json=payload)


class Records(_Base):
    def add_a_records(self, **params) -> Any:
        """Add A records to a zone (GET /tims/rest/zone/rr/addARRs)."""
        return self._c.get("zone/rr/addARRs", params=params)

    def list_aliases(self, **params) -> Any:
        return self._c.get("zone/aliasRRslist", params=params)


class Scopes(_Base):
    def create(self, **payload) -> Any:
        """Create a DHCP scope (POST /tims/rest/scope/create)."""
        return self._c.post("scope/create", json=payload)

    def delete(self, **payload) -> Any:
        return self._c.post("scope/delete", json=payload)
