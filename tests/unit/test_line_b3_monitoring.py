"""Tests of ``line_b3.monitoring``: the exact request of each function and its refusals."""

from collections.abc import Callable
import re

import pytest
import responses

from integrations_b3.errors import RequestError
from integrations_b3.line_b3 import LineSession
from integrations_b3.line_b3.monitoring import (
    fetch_alert_cfgtn,
    fetch_alert_detail,
    fetch_alert_full_detail,
    fetch_alert_list,
    fetch_alert_status,
    fetch_alerts,
    fetch_current_positions,
    fetch_last_alerts,
    fetch_position_history,
    fetch_risk_entity,
    fetch_risk_instrument,
    fetch_risk_trade_entity,
    fetch_risk_trade_instrument,
    fetch_system_events,
    register_alert_cfgtn,
)


_STR_BASE = "https://api.line.trd.cert.bvmfnet.com.br/api"
_RE_ANY = re.compile(r".*")


@pytest.mark.parametrize(
    (
        "fn_call",
        "dict_kwargs",
        "str_method",
        "str_path",
        "bytes_body",
        "str_content",
        "str_answer",
    ),
    [
        (fetch_alerts, {"alert_seq": 7}, "GET", "/v1.0/alert?alertSeq=7", None, None, "[]"),
        (
            fetch_last_alerts,
            {"filters": {"k": "v w"}},
            "GET",
            "/v1.0/alert/lastalerts?k=v+w",
            None,
            None,
            "[]",
        ),
        (
            fetch_alert_list,
            {"alert_seq": 7},
            "GET",
            "/v1.0/alert/alertlist?alertSeq=7",
            None,
            None,
            "[]",
        ),
        (
            fetch_alert_status,
            {"alert_seq": 7},
            "GET",
            "/v1.0/alert/status?alertSeq=7",
            None,
            None,
            "[]",
        ),
        (
            fetch_alert_detail,
            {"alert_seq": 7},
            "GET",
            "/v1.0/alert/detail?alertSeq=7",
            None,
            None,
            "[]",
        ),
        (
            fetch_alert_full_detail,
            {"alert_seq": 7},
            "GET",
            "/v1.0/alert/fullDetail?alertSeq=7",
            None,
            None,
            "[]",
        ),
        (
            fetch_alert_cfgtn,
            {"filters": {"k": "v w"}},
            "GET",
            "/v1.0/alertCfgtn?k=v+w",
            None,
            None,
            "[]",
        ),
        (
            register_alert_cfgtn,
            {"participant_code": 7, "body": {"name": "x"}},
            "POST",
            "/v1.0/alertCfgtn?pcptCd=7",
            (b'{"name": "x"}'),
            "application/json",
            "",
        ),
        (
            fetch_position_history,
            {"body": {"name": "x"}},
            "POST",
            "/v1.0/position/hstry",
            (b'{"name": "x"}'),
            "application/json",
            "[]",
        ),
        (
            fetch_current_positions,
            {"participant_code": 7, "entity_code": 7},
            "GET",
            "/v1.0/position/cur?brokerCode=7&entCode=7",
            None,
            None,
            "[]",
        ),
        (
            fetch_system_events,
            {"body": {"name": "x"}},
            "POST",
            "/v1.0/systemEvent",
            (b'{"name": "x"}'),
            "application/json",
            "[]",
        ),
        (
            fetch_risk_entity,
            {"filters": {"k": "v w"}},
            "GET",
            "/v1.0/riskMonitor/entity?k=v+w",
            None,
            None,
            "[]",
        ),
        (
            fetch_risk_instrument,
            {"filters": {"k": "v w"}},
            "GET",
            "/v1.0/riskMonitor/instrument?k=v+w",
            None,
            None,
            "[]",
        ),
        (
            fetch_risk_trade_entity,
            {"filters": {"k": "v w"}},
            "GET",
            "/v1.0/riskTradeMonitor/entity?k=v+w",
            None,
            None,
            "[]",
        ),
        (
            fetch_risk_trade_instrument,
            {"filters": {"k": "v w"}},
            "GET",
            "/v1.0/riskTradeMonitor/instrument?k=v+w",
            None,
            None,
            "[]",
        ),
    ],
)
@responses.activate
def test_monitoring_function_sends_the_request_of_its_endpoint(  # noqa: PLR0913
    *,
    line_session: LineSession,
    fn_call: Callable[..., object],
    dict_kwargs: dict[str, object],
    str_method: str,
    str_path: str,
    bytes_body: bytes | None,
    str_content: str | None,
    str_answer: str,
) -> None:
    """Method, URL, headers and body are the ones of the endpoint.

    Parameters
    ----------
    line_session : LineSession
        An open session.
    fn_call : Callable[..., object]
        Function under test.
    dict_kwargs : dict[str, object]
        Its keyword arguments.
    str_method : str
        HTTP method expected.
    str_path : str
        Path and query expected.
    bytes_body : bytes | None
        Body expected.
    str_content : str | None
        Content type expected.
    str_answer : str
        What the fake B3 answers.
    """
    responses.add(str_method, _RE_ANY, body=str_answer)
    fn_call(line_session, **dict_kwargs)
    cls_request = responses.calls[0].request
    assert (
        cls_request.method,
        cls_request.url,
        cls_request.headers["Authorization"],
        cls_request.headers.get("Content-Type"),
        cls_request.body,
    ) == (str_method, f"{_STR_BASE}{str_path}", "Bearer dummy-access", str_content, bytes_body)


@pytest.mark.parametrize(
    ("fn_call", "dict_kwargs", "str_answer"),
    [
        (fetch_alerts, {"alert_seq": 7}, "{}"),
        (fetch_last_alerts, {"filters": {"k": "v w"}}, "{}"),
        (fetch_alert_list, {"alert_seq": 7}, "{}"),
        (fetch_alert_status, {"alert_seq": 7}, "7"),
        (fetch_alert_detail, {"alert_seq": 7}, "7"),
        (fetch_alert_full_detail, {"alert_seq": 7}, "7"),
        (fetch_alert_cfgtn, {"filters": {"k": "v w"}}, "{}"),
        (fetch_position_history, {"body": {"name": "x"}}, "{}"),
        (fetch_current_positions, {"participant_code": 7, "entity_code": 7}, "7"),
        (fetch_system_events, {"body": {"name": "x"}}, "{}"),
        (fetch_risk_entity, {"filters": {"k": "v w"}}, "7"),
        (fetch_risk_instrument, {"filters": {"k": "v w"}}, "7"),
        (fetch_risk_trade_entity, {"filters": {"k": "v w"}}, "7"),
        (fetch_risk_trade_instrument, {"filters": {"k": "v w"}}, "7"),
    ],
)
@responses.activate
def test_monitoring_query_answered_in_another_shape_raises(
    *,
    line_session: LineSession,
    fn_call: Callable[..., object],
    dict_kwargs: dict[str, object],
    str_answer: str,
) -> None:
    """A changed shape is an error, never data.

    Parameters
    ----------
    line_session : LineSession
        An open session.
    fn_call : Callable[..., object]
        Function under test.
    dict_kwargs : dict[str, object]
        Its keyword arguments.
    str_answer : str
        An answer of another shape.
    """
    responses.add(responses.GET, _RE_ANY, body=str_answer)
    responses.add(responses.POST, _RE_ANY, body=str_answer)
    with pytest.raises(RequestError, match="answer is not a"):
        fn_call(line_session, **dict_kwargs)
