import socket
import re
import logging
from typing import Optional, Tuple

logger = logging.getLogger(__name__)

def clean_mac(mac: str) -> str:
    """Normalize MAC address string by stripping delimiters."""
    cleaned = re.sub(r'[^a-fA-F0-9]', '', mac)
    if len(cleaned) != 12:
        raise ValueError(f"Invalid MAC address format: {mac}")
    return cleaned

def create_magic_packet(mac: str) -> bytes:
    """Create a 102-byte WoL magic packet (6x FF + 16x MAC)."""
    cleaned = clean_mac(mac)
    mac_bytes = bytes.fromhex(cleaned)
    return b'\xff' * 6 + mac_bytes * 16

def send_wol_packet(mac: str, broadcast_ip: str = "255.255.255.255", port: int = 9) -> Tuple[bool, Optional[str]]:
    """Transmits a Wake-on-LAN UDP broadcast packet to power on a target workstation."""
    try:
        packet = create_magic_packet(mac)
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            sock.settimeout(2.0)
            sock.sendto(packet, (broadcast_ip, port))
        logger.info(f"Sent WoL magic packet to {mac} via {broadcast_ip}:{port}")
        return True, None
    except Exception as e:
        error_msg = f"Failed to send WoL to {mac}: {str(e)}"
        logger.error(error_msg)
        return False, error_msg
