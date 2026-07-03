"""Provision a subnet, an object and a DHCP scope in ~20 lines."""
import os
from tcpwave import TcpwaveClient

tw = TcpwaveClient(
    os.environ["TCPWAVE_URL"],                 # https://ipam.example.com
    token=os.environ.get("TCPWAVE_TOKEN"),     # or cert=("client.crt","client.key")
    verify=os.environ.get("TCPWAVE_CA", True),
)

# 1. carve a subnet
tw.subnets.create("10.40.8.0", 24, organization_name="Acme",
                  name="branch-042", router_address="10.40.8.1")

# 2. track a host in it (creates DNS via IPAM policy)
tw.objects.create("10.40.8.10", "core-sw-042", "10.40.8.0",
                  organization_name="Acme")

# 3. lease the rest
tw.scopes.create(name="branch-042-pool", subnet_address="10.40.8.0",
                 start_address="10.40.8.100", end_address="10.40.8.200",
                 organization_name="Acme")

# raw access to any of the 2,200+ endpoints:
print(tw.get("hierarchy/network/list", params={"organization_name": "Acme"}))
