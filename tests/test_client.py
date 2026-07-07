import pytest
import responses

from scps_client import (
    SCPSAPIError,
    SCPSAuthError,
    UrbanDatasetGatewayClient,
)

BASE = "https://scp.test/webservices/rest/"
WS = BASE + "UrbanDatasetGateway/"


@responses.activate
def test_test_method_get():
    responses.add(
        responses.GET, WS + "test",
        json={"code": "00", "message": "Successful"}, status=200,
    )
    c = UrbanDatasetGatewayClient(BASE)
    r = c.test()
    assert r.code == "00"


@responses.activate
def test_login_success_sets_token():
    responses.add(
        responses.POST, WS + "login",
        json={"code": "01", "message": "Authentication Successful", "token": "abc"},
        status=200,
    )
    c = UrbanDatasetGatewayClient(BASE, "u", "p")
    r = c.login()
    assert r.token == "abc"
    assert c.token == "abc"


@responses.activate
def test_login_failure_raises():
    responses.add(
        responses.POST, WS + "login",
        json={"code": "11", "message": "Authentication Failure", "token": ""},
        status=200,
    )
    c = UrbanDatasetGatewayClient(BASE, "u", "p")
    with pytest.raises(SCPSAuthError):
        c.login()


@responses.activate
def test_push_success():
    responses.add(
        responses.POST, WS + "login",
        json={"code": "01", "message": "ok", "token": "t"}, status=200,
    )
    responses.add(
        responses.POST, WS + "push",
        json={"code": "02", "message": "Push Successful"}, status=200,
    )
    c = UrbanDatasetGatewayClient(BASE, "u", "p")
    c.login()
    r = c.push("res-id", {"UrbanDataset": {}})
    assert r.code == "02"


@responses.activate
def test_push_failure_raises_api_error():
    responses.add(
        responses.POST, WS + "push",
        json={"code": "21", "message": "No Permit to produce this UrbanDataset"},
        status=200,
    )
    c = UrbanDatasetGatewayClient(BASE, token="t", auto_login=False)
    with pytest.raises(SCPSAPIError) as ei:
        c.push("res-id", {"UrbanDataset": {}})
    assert ei.value.code == "21"


@responses.activate
def test_auto_relogin_on_invalid_token():
    # First push -> 12 Invalid Token
    responses.add(
        responses.POST, WS + "push",
        json={"code": "12", "message": "Invalid Token"}, status=200,
    )
    # Then login succeeds
    responses.add(
        responses.POST, WS + "login",
        json={"code": "01", "message": "ok", "token": "new"}, status=200,
    )
    # Then push succeeds
    responses.add(
        responses.POST, WS + "push",
        json={"code": "02", "message": "Push Successful"}, status=200,
    )
    c = UrbanDatasetGatewayClient(BASE, "u", "p", token="old")
    r = c.push("res", {"UrbanDataset": {}})
    assert r.code == "02"
    assert c.token == "new"


@responses.activate
def test_searching_request_body_includes_optional_nulls():
    responses.add(
        responses.POST, WS + "searchingRequest",
        json={"code": "03", "message": "Request-Response Successful", "dataset": []},
        status=200,
    )
    c = UrbanDatasetGatewayClient(BASE, token="t", auto_login=False)
    r = c.searching_request("res", period_start="2025-01-01T00:00:00")
    assert r.code == "03"
    assert r.dataset == []
    sent = responses.calls[0].request.body
    assert b"period_start" in sent
    assert b"center_latitude" in sent  # null placeholder included


@responses.activate
def test_delete_success():
    responses.add(
        responses.POST, WS + "delete",
        json={"code": "08", "message": "Delete Successful"}, status=200,
    )
    c = UrbanDatasetGatewayClient(BASE, token="t", auto_login=False)
    r = c.delete("res", "2018-02-28T16:10:00")
    assert r.code == "08"
