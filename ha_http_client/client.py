"""Simple HTTP client for the Home Assistant REST API."""

import logging
from typing import Any, Dict, List, Optional

import requests


class SimpleHTTPHomeAssistantClient:
    """Thin HTTP client for the Home Assistant REST API.

    Requires only `requests` — no OVOS or other smart home stack dependencies.

    Args:
        url: Base URL of your Home Assistant instance (e.g. "http://homeassistant.local:8123").
        token: Long-lived access token from your HA profile page.
        timeout: Request timeout in seconds. Default 10.
        verify_ssl: Whether to verify SSL certificates. Default True.
    """

    def __init__(
        self,
        url: str,
        token: str,
        timeout: int = 10,
        verify_ssl: bool = True,
        session: Optional[requests.Session] = None,
    ):
        self.url = url.rstrip("/")
        self.token = token
        self.timeout = timeout
        self.verify_ssl = verify_ssl
        self.session = session or requests.Session()
        self.log = logging.getLogger(__name__)

    @property
    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }

    def _get(self, path: str) -> Any:
        url = f"{self.url}/api{path}"
        response = self.session.get(url, headers=self._headers, timeout=self.timeout, verify=self.verify_ssl)
        response.raise_for_status()
        return response.json()

    def _post(self, path: str, payload: Optional[Dict] = None) -> Any:
        url = f"{self.url}/api{path}"
        response = self.session.post(
            url, json=payload or {}, headers=self._headers, timeout=self.timeout, verify=self.verify_ssl
        )
        response.raise_for_status()
        return response.json()

    # --- States ---

    def get_states(self) -> List[Dict]:
        """Return all entity states from Home Assistant."""
        return self._get("/states")

    def get_state(self, entity_id: str) -> Dict:
        """Return the state of a single entity."""
        return self._get(f"/states/{entity_id}")

    # --- Services ---

    def call_service(self, domain: str, service: str, entity_id: str, **kwargs) -> Any:
        """Call a Home Assistant service.

        Args:
            domain: Service domain (e.g. "light", "switch", "climate").
            service: Service name (e.g. "turn_on", "turn_off").
            entity_id: Target entity ID.
            **kwargs: Additional service data (e.g. brightness=128, rgb_color=[255,0,0]).
        """
        payload = {"entity_id": entity_id, **kwargs}
        return self._post(f"/services/{domain}/{service}", payload)

    def turn_on(self, entity_id: str, **kwargs) -> Any:
        """Turn on a device. Pass extra kwargs for lights (brightness, rgb_color, color_name, etc.)."""
        domain = entity_id.split(".")[0]
        return self.call_service(domain, "turn_on", entity_id, **kwargs)

    def turn_off(self, entity_id: str) -> Any:
        """Turn off a device."""
        domain = entity_id.split(".")[0]
        return self.call_service(domain, "turn_off", entity_id)

    def set_brightness(self, entity_id: str, brightness_pct: int) -> Any:
        """Set light brightness as a percentage (0-100)."""
        brightness = round(max(0, min(100, brightness_pct)) / 100 * 255)
        return self.call_service("light", "turn_on", entity_id, brightness=brightness)

    def set_color(self, entity_id: str, color_name: str) -> Any:
        """Set light color by name (e.g. "red", "warm white")."""
        return self.call_service("light", "turn_on", entity_id, color_name=color_name)

    # --- Assist ---

    def send_assist_command(self, command: str, language: str = "en") -> Dict:
        """Send a natural language command to Home Assistant Assist.

        Args:
            command: Natural language command (e.g. "turn on the kitchen lights").
            language: Language code. Default "en".
        """
        return self._post("/conversation/process", {"text": command, "language": language})
