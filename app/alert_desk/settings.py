"""Explicit environment gates and fixed participant/private transport settings."""

from ipaddress import ip_address, ip_network
from pathlib import Path
from urllib.parse import urlsplit

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.alert_desk.schema import PRIVATE_ORIGIN, PUBLIC_ORIGIN


class AlertDeskSettings(BaseSettings):
    environment: str = "development"
    alert_desk_test_enabled: bool = False
    alert_desk_production_enabled: bool = False
    alert_desk_private_ca: str = ""
    alert_desk_trust_edge_ip: bool = False
    alert_desk_public_origin: str = PUBLIC_ORIGIN
    alert_desk_private_origin: str = PRIVATE_ORIGIN

    model_config = SettingsConfigDict(env_file=".env", extra="ignore", hide_input_in_errors=True)

    @model_validator(mode="after")
    def validate_origins(self):
        production = self.environment == "production" and self.alert_desk_production_enabled
        for origin, private in (
            (self.alert_desk_public_origin, False),
            (self.alert_desk_private_origin, True),
        ):
            url = urlsplit(origin)
            local = url.hostname in {"localhost", "127.0.0.1", "::1"}
            try:
                port = url.port
            except ValueError:
                raise ValueError("Invalid Alert Desk origin port.") from None
            if (
                not url.hostname
                or url.username
                or url.password
                or (url.path and not (private and production and url.path == "/v1/alert-desk"))
                or url.query
                or url.fragment
                or origin != f"{url.scheme}://{url.netloc}{url.path}"
                or url.scheme not in {"http", "https"}
                or (url.scheme == "http" and not local)
                or (private and not production and (not local or url.scheme != "http"))
                or port == 0
            ):
                raise ValueError(
                    "Use a canonical HTTPS participant origin and a loopback private API."
                )
            if production:
                if url.scheme != "https" or local:
                    raise ValueError("Production Alert Desk requires HTTPS origins.")
                if private:
                    try:
                        address = ip_address(url.hostname)
                    except ValueError:
                        raise ValueError("Use the fixed private Operations IP address.") from None
                    if not any(address in ip_network(network) for network in (
                        "10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"
                    )):
                        raise ValueError("Use the fixed private Operations IP address.")
                    if url.path != "/v1/alert-desk" or not Path(self.alert_desk_private_ca).is_file():
                        raise ValueError("Configure the mounted private API and its trusted CA file.")
        if production and not self.alert_desk_trust_edge_ip:
            raise ValueError("Production requires the source IP rewritten by the trusted edge.")
        return self

    def require_enabled(self):
        if not enabled(self):
            raise RuntimeError("Alert Desk is disabled in this environment.")


def enabled(settings):
    return settings.environment == "development" or (
        settings.environment == "test" and settings.alert_desk_test_enabled
    ) or (
        settings.environment == "production"
        and getattr(settings, "alert_desk_production_enabled", False)
    )


def mail_origin():
    settings = AlertDeskSettings()
    settings.require_enabled()
    return settings.alert_desk_public_origin
