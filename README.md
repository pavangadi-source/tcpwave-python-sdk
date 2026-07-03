<p align="center"><b>TCPWave Python SDK</b></p>
<h3 align="center">One client for 2,200+ DDI &amp; ADC REST operations</h3>
<p align="center">DNS · DHCP · IPAM · ADC — driven from Python, the way the platform was designed to be driven.</p>

---

TCPWave is an API-first DDI platform: everything the console does, the REST API does.
This SDK gives you a hardened client (session-token **or** mutual-TLS certificate auth,
retries, typed errors) plus convenience modules for the workflows every automation needs —
and raw access to every other endpoint documented in your appliance's Swagger UI.

## Install

```bash
pip install tcpwave-sdk
```

## Authenticate

```python
from tcpwave import TcpwaveClient

# Session token
tw = TcpwaveClient("https://ipam.example.com", token="…")

# or mutual TLS — the same model TCPWave's vRA & ServiceNow integrations use
tw = TcpwaveClient("https://ipam.example.com",
                   cert=("client.crt", "client.key"), verify="ca.pem")
```

> The token header defaults to `TIMS_SESSION_TOKEN`; override with
> `token_header=` if your appliance is configured differently.

## Provision in 20 lines

```python
tw.subnets.create("10.40.8.0", 24, organization_name="Acme",
                  name="branch-042", router_address="10.40.8.1")

tw.objects.create("10.40.8.10", "core-sw-042", "10.40.8.0",
                  organization_name="Acme")

tw.scopes.create(name="branch-042-pool", subnet_address="10.40.8.0",
                 start_address="10.40.8.100", end_address="10.40.8.200",
                 organization_name="Acme")

tw.zones.force_sync(zone_name="acme.internal")   # push to the fleet, now
```

## Every endpoint, not just the wrapped ones

```python
tw.get("hierarchy/network/list", params={"organization_name": "Acme"})
tw.post("hierarchy/next_free/network", json={...})   # atomic next-free allocation
tw.put("v2/object", json={...})
```

Wrapped modules: `networks` · `subnets` · `objects` · `zones` · `records` · `scopes`.
Field names follow your appliance's Swagger document (Help → REST API) — extra
keyword arguments pass through verbatim.

## Errors & retries

Connection failures retry with backoff; API errors raise `TcpwaveError`
carrying `.status` and the parsed `.payload`.

## License

MIT © TCPWave — https://www.tcpwave.com
