"""Tests of the RCF simulator client, on fake answers shaped like the manual's examples."""

from collections.abc import Iterator
import contextlib
from datetime import UTC, date, datetime
from decimal import Decimal
import json
from pathlib import Path

import pytest
import requests
import responses
from responses import matchers

from integrations_b3.errors import AuthenticationError, RequestError, SimulationError
from integrations_b3.rcf_simulator import (
    Collateral,
    OtcContract,
    Position,
    RcfSession,
    RiskAccount,
    RiskPosition,
    Security,
    SecurityGroup,
    SwapLeg,
    fetch_calculation,
    fetch_reference_data,
    fetch_risk_accounts,
    fetch_risk_portfolio,
    open_session,
    start_calculation,
)


_STR_HOST = "https://api-listados-cert.b3.com.br"
_STR_TOKEN_URL = f"{_STR_HOST}/api/cors-app/oauth/token"
_STR_API = f"{_STR_HOST}/api/cors-app/v2"
_STR_TOKEN = '{"access_token": "dummy-access", "token_type": "Bearer", "expires_in": 3600}'  # noqa: S105 -- fake
_DICT_REFERENCE = {
    "referenceDataToken": "ref-1",
    "liquidityResourceLimitQuantity": 3100000,
    "securityGroups": [
        {
            "positionTypeId": 0,
            "securityTypeCode": 1,
            "symbols": ["PETR4"],
            "underlyingSymbols": ["PETR4"],
            "otcContracts": [{"contractCode": "SCP", "otcIndicatorContractCodes": ["DOL"]}],
        }
    ],
}
_DICT_LINE = {"symbol": "PETR4", "positionQuantity": 25668.55, "fcrValue": 25668.55}
_DICT_RESULT = {
    "referenceDate": "2018-08-31",
    "totalFcr": {"value": 25668.55},
    "status": {"requestStatus": 0, "messageStatus": []},
    "positions": [_DICT_LINE],
}
_DICT_POSITION = {
    "security": {"symbol": "PETR4"},
    "securityGroup": {"positionTypeId": 0},
    "collateral": {"positionQuantity": 30},
    "position": {"positionIdentification": 123, "longPrice": 88.4577, "tradeDate": "2018-08-31"},
}
_DICT_PORTFOLIO = {
    "calculationTimestamp": "2020-07-21T08:30:00Z",
    "riskPortfolioToken": "portfolio-1",
    "riskPositions": [_DICT_POSITION],
}


def page_body(dict_data: object, *, int_pages: int = 1, int_records: int = 1) -> str:
    """Return the text of one paged answer.

    Parameters
    ----------
    dict_data : object
        The ``data`` object.
    int_pages : int
        ``meta.totalPages``.
    int_records : int
        ``meta.totalRecords``.

    Returns
    -------
    str
        The JSON text.
    """
    return json.dumps(
        {"data": dict_data, "meta": {"totalPages": int_pages, "totalRecords": int_records}}
    )


def add_get(str_path: str, *, str_body: str, int_page: int = 1) -> None:
    """Register one page of a query.

    Parameters
    ----------
    str_path : str
        Path after ``/v2``.
    str_body : str
        Answer.
    int_page : int
        Page it answers.
    """
    responses.get(
        f"{_STR_API}{str_path}",
        body=str_body,
        match=[matchers.query_param_matcher({"Page": str(int_page)}, strict_match=False)],
    )


def open_fake(tuple_files: tuple[Path, Path], *, str_environment: str = "certification") -> object:
    """Return the context manager of a session with fake credentials.

    Parameters
    ----------
    tuple_files : tuple[Path, Path]
        Certificate and key.
    str_environment : str
        Environment.

    Returns
    -------
    object
        The context manager.
    """
    return open_session(
        client_id="id-1",
        client_secret="dummy-secret",  # noqa: S106 -- fake
        certificate_path=tuple_files[0],
        key_path=tuple_files[1],
        environment=str_environment,
    )


@pytest.fixture
def tuple_files(tmp_path: Path) -> tuple[Path, Path]:
    """Return a fake certificate and key.

    Parameters
    ----------
    tmp_path : Path
        Directory of the test.

    Returns
    -------
    tuple[Path, Path]
        Certificate and key.
    """
    path_cert, path_key = tmp_path / "a.cer", tmp_path / "a.key"
    path_cert.write_text("cert")
    path_key.write_text("key")
    return path_cert, path_key


@pytest.fixture
def mock_b3() -> Iterator[responses.RequestsMock]:
    """Answer every call from memory, starting with the login.

    Yields
    ------
    responses.RequestsMock
        The fake.
    """
    with responses.mock as cls_mock:
        cls_mock.post(_STR_TOKEN_URL, body=_STR_TOKEN)
        yield cls_mock


@pytest.fixture
def session(
    *, mock_b3: responses.RequestsMock, tuple_files: tuple[Path, Path]
) -> Iterator[RcfSession]:
    """Return an open session on the fake.

    Parameters
    ----------
    mock_b3 : responses.RequestsMock
        The fake.
    tuple_files : tuple[Path, Path]
        Certificate and key.

    Yields
    ------
    RcfSession
        The session.
    """
    with open_fake(tuple_files) as cls_session:
        yield cls_session


def test_open_session_sends_the_certificate_with_tls_verified(
    *,
    mock_b3: responses.RequestsMock,
    session: RcfSession,
    tuple_files: tuple[Path, Path],
) -> None:
    """Mutual TLS on the login, and the server is still verified.

    Parameters
    ----------
    mock_b3 : responses.RequestsMock
        The fake.
    session : RcfSession
        Open session.
    tuple_files : tuple[Path, Path]
        Certificate and key.
    """
    dict_kwargs = mock_b3.calls[0].request.req_kwargs
    assert (dict_kwargs["cert"], dict_kwargs["verify"]) == (
        (str(tuple_files[0]), str(tuple_files[1])),
        True,
    )


def test_open_session_sends_client_credentials(
    *, mock_b3: responses.RequestsMock, session: RcfSession
) -> None:
    """The form of the manual, p. 8.

    Parameters
    ----------
    mock_b3 : responses.RequestsMock
        The fake.
    session : RcfSession
        Open session.
    """
    assert mock_b3.calls[0].request.body == (
        "grant_type=client_credentials&client_id=id-1&client_secret=dummy-secret"
    )


def test_open_session_forgets_the_token_after_an_error(
    *, mock_b3: responses.RequestsMock, tuple_files: tuple[Path, Path]
) -> None:
    """Nothing usable is left behind.

    Parameters
    ----------
    mock_b3 : responses.RequestsMock
        The fake.
    tuple_files : tuple[Path, Path]
        Certificate and key.
    """
    list_sessions = []
    with contextlib.suppress(KeyError), open_fake(tuple_files) as cls_session:
        list_sessions.append(cls_session)
        raise KeyError
    assert list_sessions[0].access_token == ""


@pytest.mark.parametrize(
    ("str_environment", "str_key", "str_match"),
    [("homologation", "key", "environment"), ("production", "ENCRYPTED PRIVATE KEY", "encrypted")],
)
def test_open_session_refuses_before_any_call(
    *, tuple_files: tuple[Path, Path], str_environment: str, str_key: str, str_match: str
) -> None:
    """An unknown environment, or a key that would prompt for a password.

    Parameters
    ----------
    tuple_files : tuple[Path, Path]
        Certificate and key.
    str_environment : str
        Environment.
    str_key : str
        Text of the key file.
    str_match : str
        Word of the message.
    """
    tuple_files[1].write_text(str_key)
    with (
        pytest.raises(ValueError, match=str_match),
        open_fake(tuple_files, str_environment=str_environment),
    ):
        pass


@responses.activate
def test_open_session_refused_login_keeps_b3_text_out(*, tuple_files: tuple[Path, Path]) -> None:
    """The answer can repeat the credentials.

    Parameters
    ----------
    tuple_files : tuple[Path, Path]
        Certificate and key.
    """
    responses.post(_STR_TOKEN_URL, status=400, body="bad dummy-secret")
    with pytest.raises(AuthenticationError, match=r"^(?!.*dummy-secret)"), open_fake(tuple_files):
        pass


def test_fetch_reference_data_reads_every_field(*, session: RcfSession) -> None:
    """The answer becomes typed data.

    Parameters
    ----------
    session : RcfSession
        Open session.
    """
    add_get("/reference-data", str_body=page_body(_DICT_REFERENCE))
    cls_reference = fetch_reference_data(session)
    assert (
        cls_reference.token,
        cls_reference.liquidity_resource_limit,
        cls_reference.groups[0].otc_contracts[0].otc_indicator_contract_codes,
    ) == ("ref-1", Decimal(3100000), ("DOL",))


def test_fetch_risk_accounts_reads_all_pages(*, session: RcfSession) -> None:
    """Both pages, in order.

    Parameters
    ----------
    session : RcfSession
        Open session.
    """
    dict_first = {"riskAccounts": [{"participantId": "p", "accountId": "1"}]}
    dict_second = {"riskAccounts": [{"participantId": "p", "accountId": "2"}]}
    add_get("/risk-accounts", str_body=page_body(dict_first, int_pages=2, int_records=2))
    add_get(
        "/risk-accounts",
        str_body=page_body(dict_second, int_pages=2, int_records=2),
        int_page=2,
    )
    assert fetch_risk_accounts(session) == (RiskAccount("p", "1"), RiskAccount("p", "2"))


def test_calls_after_the_login_send_the_certificate(*, session: RcfSession) -> None:
    """Mutual TLS is not only for the token.

    Parameters
    ----------
    session : RcfSession
        Open session.
    """
    add_get("/risk-accounts", str_body=page_body({"riskAccounts": []}, int_records=0))
    fetch_risk_accounts(session)
    assert responses.calls[-1].request.req_kwargs["cert"] == session.certificate


@pytest.mark.parametrize(
    "str_body",
    [
        page_body({"riskAccounts": []}, int_pages=2, int_records=1),
        page_body({"riskAccounts": []}, int_pages=1, int_records=1),
        page_body({}),
        '{"data": {"riskAccounts": []}}',
        page_body({"riskAccounts": [{"participantId": "p"}]}),
    ],
)
def test_fetch_risk_accounts_incomplete_answer_raises(
    *, session: RcfSession, str_body: str
) -> None:
    """A missing record, list, page information or field is never a partial result.

    Parameters
    ----------
    session : RcfSession
        Open session.
    str_body : str
        Answer.
    """
    add_get("/risk-accounts", str_body=str_body)
    with pytest.raises(RequestError, match="risk-accounts"):
        fetch_risk_accounts(session)


def test_fetch_risk_accounts_refused_page_raises(*, session: RcfSession) -> None:
    """A refused second page loses the whole answer.

    Parameters
    ----------
    session : RcfSession
        Open session.
    """
    dict_data = {"riskAccounts": [{"participantId": "p", "accountId": "1"}]}
    add_get("/risk-accounts", str_body=page_body(dict_data, int_pages=2, int_records=2))
    responses.get(f"{_STR_API}/risk-accounts", status=500, body="secret text")
    with pytest.raises(RequestError, match="500"):
        fetch_risk_accounts(session)


def test_fetch_risk_accounts_pages_that_disagree_raise(*, session: RcfSession) -> None:
    """The totals must not change between pages.

    Parameters
    ----------
    session : RcfSession
        Open session.
    """
    dict_data = {"riskAccounts": [{"participantId": "p", "accountId": "1"}]}
    add_get("/risk-accounts", str_body=page_body(dict_data, int_pages=2, int_records=2))
    add_get(
        "/risk-accounts", str_body=page_body(dict_data, int_pages=2, int_records=3), int_page=2
    )
    with pytest.raises(RequestError, match="changed between pages"):
        fetch_risk_accounts(session)


def test_fetch_risk_portfolio_reads_positions_exactly(*, session: RcfSession) -> None:
    """Amounts come from the JSON text.

    Parameters
    ----------
    session : RcfSession
        Open session.
    """
    add_get("/risk-portfolio/", str_body=page_body(_DICT_PORTFOLIO))
    cls_portfolio = fetch_risk_portfolio(session, participant_id="p", account_id="a")
    assert (cls_portfolio.calculation_timestamp, cls_portfolio.positions[0]) == (
        datetime(2020, 7, 21, 8, 30, tzinfo=UTC),
        RiskPosition(
            security=Security("PETR4"),
            security_group=SecurityGroup(0),
            collateral=Collateral(Decimal(30)),
            position=Position(
                position_identification=123,
                long_price=Decimal("88.4577"),
                trade_date=date(2018, 8, 31),
            ),
        ),
    )


def test_fetch_risk_portfolio_sends_the_account(
    *, mock_b3: responses.RequestsMock, session: RcfSession
) -> None:
    """The parameters of the manual, p. 19.

    Parameters
    ----------
    mock_b3 : responses.RequestsMock
        The fake.
    session : RcfSession
        Open session.
    """
    add_get("/risk-portfolio/", str_body=page_body(_DICT_PORTFOLIO))
    fetch_risk_portfolio(session, participant_id="p", account_id="a", end_of_day=True)
    assert mock_b3.calls[-1].request.params == {
        "participantId": "p",
        "accountId": "a",
        "isEod": "true",
        "Page": "1",
    }


def test_fetch_risk_portfolio_unknown_field_raises(*, session: RcfSession) -> None:
    """A field this client does not know is never dropped.

    Parameters
    ----------
    session : RcfSession
        Open session.
    """
    dict_data = {**_DICT_PORTFOLIO, "riskPositions": [{**_DICT_POSITION, "future": {}}]}
    add_get("/risk-portfolio/", str_body=page_body(dict_data))
    with pytest.raises(RequestError, match="future"):
        fetch_risk_portfolio(session, participant_id="p", account_id="a")


def test_start_calculation_posts_the_manual_body(
    *, mock_b3: responses.RequestsMock, session: RcfSession
) -> None:
    """The body of p. 25-27, with every digit.

    Parameters
    ----------
    mock_b3 : responses.RequestsMock
        The fake.
    session : RcfSession
        Open session.
    """
    add_get("/reference-data", str_body=page_body(_DICT_REFERENCE))
    add_get("/risk-portfolio/", str_body=page_body(_DICT_PORTFOLIO))
    mock_b3.post(f"{_STR_API}/fcr-calculation", body='{"data": {"riskCalculationToken": "c-1"}}')
    start_calculation(
        session,
        positions=[
            RiskPosition(
                security=Security("PETR4"),
                security_group=SecurityGroup(0),
                position=Position(long_price=Decimal("88.4577"), trade_date=date(2018, 8, 31)),
            )
        ],
        reference_data=fetch_reference_data(session),
        liquidity_resource=Decimal("25668.55"),
        portfolio=fetch_risk_portfolio(session, participant_id="p", account_id="a"),
        excluded_positions=[123],
    )
    assert mock_b3.calls[-1].request.body.decode() == (
        '{"data": {"referenceData": {"referenceDataToken": "ref-1"}, "riskPortfolioToken":'
        ' "portfolio-1",'
        ' "liquidityResource": {"value": 25668.55}, "riskPositions": [{"security": {"symbol":'
        ' "PETR4"}, "securityGroup": {"positionTypeId": 0}, "position": {"tradeDate":'
        ' "2018-08-31", "longPrice": 88.4577}}], "positionExclusions":'
        ' [{"positionIdentification": 123}]}}'
    )


@pytest.mark.parametrize(
    "dict_answer", [{"status": 500}, {"status": 504}, {"body": requests.ReadTimeout()}]
)
def test_start_calculation_refused_is_not_retried(
    *, mock_b3: responses.RequestsMock, session: RcfSession, dict_answer: dict[str, object]
) -> None:
    """Each simulation is charged, and a timeout does not say whether it ran.

    Parameters
    ----------
    mock_b3 : responses.RequestsMock
        The fake.
    session : RcfSession
        Open session.
    dict_answer : dict[str, object]
        Refusal or no answer.
    """
    add_get("/reference-data", str_body=page_body(_DICT_REFERENCE))
    cls_reference = fetch_reference_data(session)
    mock_b3.post(f"{_STR_API}/fcr-calculation", **dict_answer)
    with contextlib.suppress(RequestError):
        start_calculation(
            session,
            positions=[RiskPosition(security=Security("PETR4"))],
            reference_data=cls_reference,
            liquidity_resource=Decimal(0),
        )
    assert len(mock_b3.calls) == 3


def test_start_calculation_refused_says_it_may_be_charged(
    *, mock_b3: responses.RequestsMock, session: RcfSession
) -> None:
    """The caller is warned before trying again.

    Parameters
    ----------
    mock_b3 : responses.RequestsMock
        The fake.
    session : RcfSession
        Open session.
    """
    add_get("/reference-data", str_body=page_body(_DICT_REFERENCE))
    cls_reference = fetch_reference_data(session)
    mock_b3.post(f"{_STR_API}/fcr-calculation", status=504)
    with pytest.raises(RequestError, match="may have been charged"):
        start_calculation(
            session,
            positions=[RiskPosition(security=Security("PETR4"))],
            reference_data=cls_reference,
            liquidity_resource=Decimal(0),
        )


def test_start_calculation_without_portfolio_or_position_raises(*, session: RcfSession) -> None:
    """Nothing to simulate, so nothing is charged.

    Parameters
    ----------
    session : RcfSession
        Open session.
    """
    add_get("/reference-data", str_body=page_body(_DICT_REFERENCE))
    cls_reference = fetch_reference_data(session)
    with pytest.raises(ValueError, match="position"):
        start_calculation(session, reference_data=cls_reference, liquidity_resource=Decimal(0))


def test_position_with_a_float_price_raises() -> None:
    """A float never reaches the body."""
    with pytest.raises(TypeError, match="(?i)long_price"):
        Position(long_price=88.4577)


def test_fetch_calculation_reads_total_and_lines(*, session: RcfSession) -> None:
    """The result by instrument, p. 24-25.

    Parameters
    ----------
    session : RcfSession
        Open session.
    """
    add_get("/fcr-calculation/c-1", str_body=page_body(_DICT_RESULT))
    cls_result = fetch_calculation(session, calculation_token="c-1")  # noqa: S106 -- fake
    assert (cls_result.reference_date, cls_result.total_fcr, cls_result.lines[0].fcr_value) == (
        date(2018, 8, 31),
        Decimal("25668.55"),
        Decimal("25668.55"),
    )


def test_fetch_calculation_error_status_raises(*, session: RcfSession) -> None:
    """A status other than 0 refuses the result and carries B3's messages.

    Parameters
    ----------
    session : RcfSession
        Open session.
    """
    dict_status = {"requestStatus": 1, "messageStatus": ["erro 1"]}
    add_get("/fcr-calculation/c-1", str_body=page_body({"status": dict_status}))
    with pytest.raises(SimulationError, match="requestStatus 1: erro 1"):
        fetch_calculation(session, calculation_token="c-1")  # noqa: S106 -- fake


def test_fetch_calculation_success_keeps_the_messages(*, session: RcfSession) -> None:
    """The example of p. 24: status 0 with a message is a paid result, not a refusal.

    Parameters
    ----------
    session : RcfSession
        Open session.
    """
    dict_data = {**_DICT_RESULT, "status": {"requestStatus": 0, "messageStatus": ["erro 1"]}}
    add_get("/fcr-calculation/c-1", str_body=page_body(dict_data))
    cls_result = fetch_calculation(session, calculation_token="c-1")  # noqa: S106 -- fake
    assert (cls_result.total_fcr, cls_result.messages) == (Decimal("25668.55"), ("erro 1",))


def test_start_calculation_on_a_closed_session_does_not_warn_of_a_charge(
    *, mock_b3: responses.RequestsMock, tuple_files: tuple[Path, Path]
) -> None:
    """Nothing was sent, so nothing can have been charged.

    Parameters
    ----------
    mock_b3 : responses.RequestsMock
        The fake.
    tuple_files : tuple[Path, Path]
        Certificate and key.
    """
    add_get("/reference-data", str_body=page_body(_DICT_REFERENCE))
    with open_fake(tuple_files) as cls_session:
        cls_reference = fetch_reference_data(cls_session)
    with pytest.raises(AuthenticationError, match=r"^(?!.*charged)"):
        start_calculation(
            cls_session,
            positions=[RiskPosition(security=Security("PETR4"))],
            reference_data=cls_reference,
            liquidity_resource=Decimal(0),
        )


@pytest.mark.parametrize(
    "str_body",
    [
        page_body({k: v for k, v in _DICT_RESULT.items() if k != "status"}),
        page_body({**_DICT_RESULT, "totalFcr": {}}),
        page_body(_DICT_RESULT, int_records=2),
    ],
)
def test_fetch_calculation_changed_answer_raises_without_the_token(
    *, session: RcfSession, str_body: str
) -> None:
    """A missing status, total or line, and the message does not quote the token.

    Parameters
    ----------
    session : RcfSession
        Open session.
    str_body : str
        Answer.
    """
    add_get("/fcr-calculation/calc-token-9", str_body=str_body)
    with pytest.raises(RequestError, match=r"^(?!.*calc-token-9)"):
        fetch_calculation(session, calculation_token="calc-token-9")  # noqa: S106 -- fake


@pytest.mark.parametrize("str_token", ["", " ", ".."])
def test_fetch_calculation_unsafe_token_raises(*, session: RcfSession, str_token: str) -> None:
    """A token that would address another resource.

    Parameters
    ----------
    session : RcfSession
        Open session.
    str_token : str
        Token.
    """
    with pytest.raises(ValueError, match="calculation token"):
        fetch_calculation(session, calculation_token=str_token)


def test_fetch_risk_accounts_after_the_session_ends_raises(
    *, mock_b3: responses.RequestsMock, tuple_files: tuple[Path, Path]
) -> None:
    """A closed session sends nothing.

    Parameters
    ----------
    mock_b3 : responses.RequestsMock
        The fake.
    tuple_files : tuple[Path, Path]
        Certificate and key.
    """
    with open_fake(tuple_files) as cls_session:
        pass
    with pytest.raises(AuthenticationError, match="closed"):
        fetch_risk_accounts(cls_session)


def test_start_calculation_writes_the_legs_of_an_otc_contract(
    *, mock_b3: responses.RequestsMock, session: RcfSession
) -> None:
    """Nested lists keep B3's names and every digit (p. 26).

    Parameters
    ----------
    mock_b3 : responses.RequestsMock
        The fake.
    session : RcfSession
        Open session.
    """
    add_get("/reference-data", str_body=page_body(_DICT_REFERENCE))
    mock_b3.post(f"{_STR_API}/fcr-calculation", body='{"data": {"riskCalculationToken": "c-1"}}')
    start_calculation(
        session,
        positions=[
            RiskPosition(
                otc_contract=OtcContract(
                    swap_legs=(SwapLeg(start_price=Decimal("22.54"), swap_leg_type=1),)
                )
            )
        ],
        reference_data=fetch_reference_data(session),
        liquidity_resource=Decimal(0),
    )
    assert (
        '"riskPositions": [{"otcContract": {"swapLegs": [{"startPrice": 22.54,'
        ' "swapLegType": 1}]}}]'
    ) in mock_b3.calls[-1].request.body.decode()


def test_fetch_risk_portfolio_bad_date_raises(*, session: RcfSession) -> None:
    """A date that is not ISO text is a changed answer.

    Parameters
    ----------
    session : RcfSession
        Open session.
    """
    dict_data = {**_DICT_PORTFOLIO, "calculationTimestamp": "21/07/2020"}
    add_get("/risk-portfolio/", str_body=page_body(dict_data))
    with pytest.raises(RequestError, match="not a date"):
        fetch_risk_portfolio(session, participant_id="p", account_id="a")


def test_position_with_a_datetime_as_date_raises() -> None:
    """A datetime passes as a date, and would be sent with its time in a charged body."""
    with pytest.raises(TypeError, match="trade_date"):
        Position(trade_date=datetime(2018, 8, 31, 8, 30, tzinfo=UTC))


def test_start_calculation_exclusion_without_a_portfolio_raises(*, session: RcfSession) -> None:
    """There is nothing to exclude, so the mistake must not cost a simulation.

    Parameters
    ----------
    session : RcfSession
        Open session.
    """
    add_get("/reference-data", str_body=page_body(_DICT_REFERENCE))
    cls_reference = fetch_reference_data(session)
    with pytest.raises(ValueError, match="portfolio"):
        start_calculation(
            session,
            positions=[RiskPosition(security=Security("PETR4"))],
            reference_data=cls_reference,
            liquidity_resource=Decimal(0),
            excluded_positions=[123],
        )


def test_fetch_reference_data_without_any_group_raises(*, session: RcfSession) -> None:
    """Its records are not counted, so an empty page is the only sign of a hole.

    Parameters
    ----------
    session : RcfSession
        Open session.
    """
    add_get("/reference-data", str_body=page_body({**_DICT_REFERENCE, "securityGroups": []}))
    with pytest.raises(RequestError, match="empty"):
        fetch_reference_data(session)


def test_fetch_reference_data_empty_last_page_raises(*, session: RcfSession) -> None:
    """A later page that comes empty loses its groups.

    Parameters
    ----------
    session : RcfSession
        Open session.
    """
    add_get("/reference-data", str_body=page_body(_DICT_REFERENCE, int_pages=2))
    add_get(
        "/reference-data",
        str_body=page_body({**_DICT_REFERENCE, "securityGroups": []}, int_pages=2),
        int_page=2,
    )
    with pytest.raises(RequestError, match="empty"):
        fetch_reference_data(session)


@responses.activate
def test_open_session_in_production_uses_the_urls_of_p9(*, tuple_files: tuple[Path, Path]) -> None:
    """The token path of production has another shape than the certification one.

    Parameters
    ----------
    tuple_files : tuple[Path, Path]
        Certificate and key.
    """
    str_host = "https://api-listados.b3.com.br"
    responses.post(f"{str_host}/cors-app/api/oauth/token", body=_STR_TOKEN)
    with open_fake(tuple_files, str_environment="production") as cls_session:
        assert cls_session.base_url == f"{str_host}/api/cors-app/v2"


def test_start_calculation_exclusion_outside_the_copy_raises(*, session: RcfSession) -> None:
    """A mistyped id excludes nothing, so it must not cost a simulation.

    Parameters
    ----------
    session : RcfSession
        Open session.
    """
    add_get("/reference-data", str_body=page_body(_DICT_REFERENCE))
    add_get("/risk-portfolio/", str_body=page_body(_DICT_PORTFOLIO))
    cls_reference = fetch_reference_data(session)
    cls_portfolio = fetch_risk_portfolio(session, participant_id="p", account_id="a")
    with pytest.raises(ValueError, match="not a line"):
        start_calculation(
            session,
            reference_data=cls_reference,
            liquidity_resource=Decimal(0),
            portfolio=cls_portfolio,
            excluded_positions=[124],
        )


@pytest.mark.parametrize(
    ("dict_answer", "str_reason"),
    [
        ({"body": requests.ConnectTimeout("secret text")}, "ConnectTimeout"),
        ({"body": requests.ReadTimeout("secret text")}, "ReadTimeout"),
        ({"body": "secret text"}, "200 the answer is not JSON"),
        ({"status": 500, "body": "secret text"}, "500"),
    ],
)
def test_fetch_risk_accounts_error_names_the_cause_only(
    *, session: RcfSession, dict_answer: dict[str, object], str_reason: str
) -> None:
    """The cause tells a connect timeout from a read one, without any other text.

    Parameters
    ----------
    session : RcfSession
        Open session.
    dict_answer : dict[str, object]
        No answer, or a bad one.
    str_reason : str
        End of the message.
    """
    responses.get(f"{_STR_API}/risk-accounts", **dict_answer)
    with pytest.raises(RequestError, match=rf"^GET /risk-accounts: {str_reason}$"):
        fetch_risk_accounts(session)


@responses.activate
def test_open_session_without_an_answer_names_the_cause(*, tuple_files: tuple[Path, Path]) -> None:
    """A certificate the server refuses is not the same as a timeout.

    Parameters
    ----------
    tuple_files : tuple[Path, Path]
        Certificate and key.
    """
    responses.post(_STR_TOKEN_URL, body=requests.exceptions.SSLError("secret text"))
    with pytest.raises(RequestError, match=r"oauth/token: SSLError$"), open_fake(tuple_files):
        pass


@pytest.mark.parametrize("str_token", [" ", ".", ".."])
def test_start_calculation_token_that_cannot_be_fetched_raises(
    *, mock_b3: responses.RequestsMock, session: RcfSession, str_token: str
) -> None:
    """A receipt ``fetch_calculation`` refuses is not a success, and may have been charged.

    Parameters
    ----------
    mock_b3 : responses.RequestsMock
        The fake.
    session : RcfSession
        Open session.
    str_token : str
        Token B3 answers.
    """
    add_get("/reference-data", str_body=page_body(_DICT_REFERENCE))
    cls_reference = fetch_reference_data(session)
    mock_b3.post(
        f"{_STR_API}/fcr-calculation",
        json={"data": {"riskCalculationToken": str_token}},
    )
    str_message = (
        "^/fcr-calculation: riskCalculationToken cannot be fetched; "
        "not retried, because the simulation may have been charged$"
    )
    with pytest.raises(RequestError, match=str_message):
        start_calculation(
            session,
            positions=[RiskPosition(security=Security("PETR4"))],
            reference_data=cls_reference,
            liquidity_resource=Decimal(0),
        )


@pytest.mark.parametrize("int_pages", [0, -1])
def test_fetch_reference_data_without_a_positive_page_total_raises(
    *, session: RcfSession, int_pages: int
) -> None:
    """Records with no page to hold them make the paging information worthless.

    Parameters
    ----------
    session : RcfSession
        Open session.
    int_pages : int
        ``meta.totalPages``.
    """
    add_get("/reference-data", str_body=page_body(_DICT_REFERENCE, int_pages=int_pages))
    with pytest.raises(RequestError, match="totalPages"):
        fetch_reference_data(session)


def test_fetch_risk_accounts_empty_answer_with_no_page_is_valid(*, session: RcfSession) -> None:
    """A credential with no account has nothing to page through.

    Parameters
    ----------
    session : RcfSession
        Open session.
    """
    str_body = page_body({"riskAccounts": []}, int_pages=0, int_records=0)
    add_get("/risk-accounts", str_body=str_body)
    assert fetch_risk_accounts(session) == ()


def test_fetch_reference_data_reads_the_limit_as_the_table_names_it(
    *, session: RcfSession
) -> None:
    """The name of p. 13, when the one of the example on p. 14 is not there.

    Parameters
    ----------
    session : RcfSession
        Open session.
    """
    dict_data = {**_DICT_REFERENCE, "liquidityResourceLimit": 5}
    del dict_data["liquidityResourceLimitQuantity"]
    add_get("/reference-data", str_body=page_body(dict_data))
    assert fetch_reference_data(session).liquidity_resource_limit == Decimal(5)
