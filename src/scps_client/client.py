"""SCPS UrbanDatasetGateway REST client (Communication 2.0)."""
from __future__ import annotations

import logging
from urllib.parse import urljoin

import requests

from .codes import is_success
from .exceptions import SCPSAPIError, SCPSAuthError, SCPSHTTPError
from .models import APIResponse, LoginResult

logger = logging.getLogger(__name__)

DEFAULT_TIMEOUT = 30  # seconds


class UrbanDatasetGatewayClient:
    """
    Client for the SCPS ``UrbanDatasetGateway`` web service.

    Example
    -------
    >>> with UrbanDatasetGatewayClient(
    ...     base_url="https://scp.example.org/webservices/rest/",
    ...     username="u", password="p",
    ... ) as client:
    ...     client.push(resource_id="SCP-1_...", dataset={"UrbanDataset": {}})
    """

    def __init__(
        self,
        base_url: str,
        username: str | None = None,
        password: str | None = None,
        *,
        token: str | None = None,
        timeout: float = DEFAULT_TIMEOUT,
        verify_ssl: bool = True,
        session: requests.Session | None = None,
        auto_login: bool = True,
    ) -> None:
        if not base_url.endswith("/"):
            base_url += "/"
        self._service_url = urljoin(base_url, "UrbanDatasetGateway/")
        self._username = username
        self._password = password
        self._token = token
        self._timeout = timeout
        self._verify_ssl = verify_ssl
        self._session = session or requests.Session()
        self._auto_login = auto_login

    # ---------- context manager ----------
    def __enter__(self) -> "UrbanDatasetGatewayClient":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        try:
            if self._token:
                self.logout()
        except Exception:  # noqa: BLE001
            logger.debug("logout on __exit__ failed", exc_info=True)
        self._session.close()

    # ---------- properties ----------
    @property
    def token(self) -> str | None:
        return self._token

    # ---------- low-level HTTP ----------
    def _url(self, method: str) -> str:
        return urljoin(self._service_url, method)

    def _headers(self, *, auth: bool = True) -> dict[str, str]:
        h = {"Content-Type": "application/json", "Accept": "application/json"}
        if auth and self._token:
            h["Authorization"] = f"Bearer {self._token}"
        return h

    def _request(
        self,
        method: str,
        *,
        json_body: dict | None = None,
        http_method: str = "POST",
        auth: bool = True,
    ) -> dict:
        url = self._url(method)
        logger.debug("SCPS %s %s body=%s", http_method, url, json_body)
        try:
            resp = self._session.request(
                http_method,
                url,
                json=json_body,
                headers=self._headers(auth=auth),
                timeout=self._timeout,
                verify=self._verify_ssl,
            )
        except requests.RequestException as e:
            raise SCPSHTTPError(0, f"Network error: {e}") from e

        if resp.status_code == 401:
            raise SCPSAuthError("11", "Authentication Failure", payload={"http": 401})
        if not resp.ok:
            raise SCPSHTTPError(resp.status_code, resp.reason, body=resp.text)

        try:
            data = resp.json()
        except ValueError as e:
            raise SCPSHTTPError(
                resp.status_code, "Invalid JSON response", body=resp.text
            ) from e
        return data

    def _call(self, method: str, body: dict | None = None) -> APIResponse:
        """POST with auth + auto-login on invalid token (HTTP 401 or code 11/12)."""
        try:
            data = self._request(method, json_body=body or {})
            return self._parse(data)
        except SCPSAuthError:
            if not (self._auto_login and self._username and self._password):
                raise
            logger.info("Token invalid/missing on %s, re-authenticating", method)
            self.login()
            data = self._request(method, json_body=body or {})
            return self._parse(data)

    @staticmethod
    def _parse(data: dict) -> APIResponse:
        code = str(data.get("code", ""))
        message = data.get("message", "")
        detail = data.get("detail")
        dataset = data.get("dataset")

        if not is_success(code):
            exc_cls = SCPSAuthError if code in ("11", "12") else SCPSAPIError
            raise exc_cls(code, message, detail=detail, payload=data)

        return APIResponse(
            code=code, message=message, detail=detail, dataset=dataset, raw=data
        )

    # ---------- 4.1 test ----------
    def test(self) -> APIResponse:
        data = self._request("test", http_method="GET", auth=False)
        return self._parse(data)

    # ---------- 4.2 login ----------
    def login(
        self, username: str | None = None, password: str | None = None
    ) -> LoginResult:
        u = username or self._username
        p = password or self._password
        if not u or not p:
            raise ValueError("username and password are required for login")

        data = self._request(
            "login", json_body={"username": u, "password": p}, auth=False
        )
        code = str(data.get("code", ""))
        message = data.get("message", "")
        token = data.get("token", "") or ""

        if not is_success(code) or not token:
            raise SCPSAuthError(
                code or "11", message or "Authentication Failure", payload=data
            )

        self._username, self._password, self._token = u, p, token
        return LoginResult(code=code, message=message, token=token)

    # ---------- 4.3 isAlive ----------
    def is_alive(self) -> APIResponse:
        if not self._token:
            raise SCPSAuthError("12", "Invalid Token")
        data = self._request("isAlive", json_body={})
        return self._parse(data)

    # ---------- 4.4 logout ----------
    def logout(self) -> APIResponse:
        if not self._token:
            return APIResponse(code="09", message="Logout Successful (no token)")
        try:
            return self._call("logout")
        finally:
            self._token = None

    # ---------- 4.5 push ----------
    def push(self, resource_id: str, dataset: dict) -> APIResponse:
        return self._call("push", {"resource_id": resource_id, "dataset": dataset})

    # ---------- 4.6 basicRequest ----------
    def basic_request(self, resource_id: str) -> APIResponse:
        return self._call("basicRequest", {"resource_id": resource_id})

    # ---------- 4.7 lastRequest ----------
    def last_request(self, resource_id: str) -> APIResponse:
        return self._call("lastRequest", {"resource_id": resource_id})

    # ---------- 4.8 specificRequest ----------
    def specific_request(self, resource_id: str, timestamp: str) -> APIResponse:
        return self._call(
            "specificRequest", {"resource_id": resource_id, "timestamp": timestamp}
        )

    # ---------- 4.9 searchingRequest ----------
    def searching_request(
        self,
        resource_id: str,
        *,
        period_start: str | None = None,
        period_end: str | None = None,
        center_latitude: float | None = None,
        center_longitude: float | None = None,
        distance: float | None = None,
    ) -> APIResponse:
        body = {
            "resource_id": resource_id,
            "period_start": period_start,
            "period_end": period_end,
            "center_latitude": center_latitude,
            "center_longitude": center_longitude,
            "distance": distance,
        }
        return self._call("searchingRequest", body)

    # ---------- 4.10 searchingByPropertyRequest ----------
    def searching_by_property_request(
        self,
        resource_id: str,
        property_name: str,
        property_value: str,
        *,
        period_start: str | None = None,
        period_end: str | None = None,
        center_latitude: float | None = None,
        center_longitude: float | None = None,
        distance: float | None = None,
    ) -> APIResponse:
        body = {
            "resource_id": resource_id,
            "property_name": property_name,
            "property_value": property_value,
            "period_start": period_start,
            "period_end": period_end,
            "center_latitude": center_latitude,
            "center_longitude": center_longitude,
            "distance": distance,
        }
        return self._call("searchingByPropertyRequest", body)

    # ---------- 4.11 deepSearchingRequest ----------
    def deep_searching_request(
        self,
        resource_id: str,
        *,
        period_start: str | None = None,
        period_end: str | None = None,
        center_latitude: float | None = None,
        center_longitude: float | None = None,
        distance: float | None = None,
        property_label: str | None = None,
        property_value: str | None = None,
    ) -> APIResponse:
        body = {
            "resource_id": resource_id,
            "period_start": period_start,
            "period_end": period_end,
            "center_latitude": center_latitude,
            "center_longitude": center_longitude,
            "distance": distance,
            "property_label": property_label,
            "property_value": property_value,
        }
        return self._call("deepSearchingRequest", body)

    # ---------- 4.12 delete ----------
    def delete(self, resource_id: str, timestamp: str) -> APIResponse:
        return self._call(
            "delete", {"resource_id": resource_id, "timestamp": timestamp}
        )

    # ---------- Best Practice B.1 ----------
    def push_with_best_practice(self, resource_id: str, dataset: dict) -> APIResponse:
        """
        Recommended sequence from Appendix B.1:

        1. test (retry once on failure)
        2. isAlive -> if ok, skip login
        3. login   -> if isAlive fails or no token
        4. push
        """
        try:
            self.test()
        except SCPSHTTPError:
            self.test()

        need_login = True
        if self._token:
            try:
                self.is_alive()
                need_login = False
            except SCPSAuthError:
                need_login = True

        if need_login:
            self.login()

        return self.push(resource_id, dataset)
