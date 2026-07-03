"""TCPWave Python SDK — one client for the entire DDI + ADC REST surface."""
from .client import TcpwaveClient, TcpwaveError

__all__ = ["TcpwaveClient", "TcpwaveError"]
__version__ = "0.1.0"
