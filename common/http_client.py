import requests

from common.config import REQUEST_TIMEOUT
from common.errors import ServiceUnavailableError


def call_service(service_name, method, url, **kwargs):
    kwargs.setdefault("timeout", REQUEST_TIMEOUT)
    try:
        return requests.request(method, url, **kwargs)
    except requests.RequestException as exc:
        raise ServiceUnavailableError(f"{service_name} service is unavailable") from exc


def raise_unless_status(response, service_name, expected=(200,)):
    if response.status_code not in expected:
        raise ServiceUnavailableError(
            f"{service_name} service returned an unexpected response "
            f"({response.status_code})"
        )


def json_body(response, service_name):
    try:
        return response.json()
    except ValueError as exc:
        raise ServiceUnavailableError(
            f"{service_name} service returned an invalid response"
        ) from exc
