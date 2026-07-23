import logging
import common
import pytest

LOGGER = logging.getLogger(__name__)


@pytest.mark.parametrize(
    "symbol, amount, price, side, type, options, status_code",
    [
        ("BTCUSD", "1", "valid", "buy", "exchange limit", [], 200),
        ("BTCUSD", "1", "valid", "sell", "exchange limit", [], 200),
        ("BTCUSD", "1", "valid", "buy", "exchange limit", ["maker-or-cancel"], 200),
        ("BTCUSD", "1", "valid", "buy", "exchange limit", ["immediate-or-cancel"], 200),
        ("BTCUSD", "1", "valid", "buy", "exchange limit", ["fill-or-kill"], 200),
        ("BTCUSD", "1", "valid", "sell", "exchange limit", ["maker-or-cancel"], 200),
        (
            "BTCUSD",
            "1",
            "valid",
            "sell",
            "exchange limit",
            ["immediate-or-cancel"],
            200,
        ),
        ("BTCUSD", "1", "valid", "sell", "exchange limit", ["fill-or-kill"], 200),
        ("BTCUSD", "1", "valid", "buy", "exchange stop limit", [], 200),
        ("BTCUSD", "1", "valid", "sell", "exchange stop limit", [], 200),
    ],
    ids=(
        "ExchangeLimit- Buy",
        "ExchangeLimit- Sell",
        "ExchangeLimit- Buy['maker-or-cancel']",
        "ExchangeLimit- Buy['immediate-or-cancel']",
        "ExchangeLimit- Buy['fill-or-kill']",
        "ExchangeLimit- Sell['maker-or-cancel']",
        "ExchangeLimit- Sell['immediate-or-cancel']",
        "ExchangeLimit- Sell['fill-or-kill']",
        "StopLimit- Buy",
        "StopLimit- Sell",
    ),
)
def test_happy_path(symbol, amount, price, side, type, options, status_code):
    common.init()
    # Create Payload for request
    payload = common.create_new_order_payload(
        symbol, amount, price, side, type, options
    )
    LOGGER.info("The payload for request is {}".format(payload))
    # Create Signature
    signature, b64 = common.create_signature(payload, "Valid")
    # Create Header
    request_header = common.create_request_header("Valid", b64, signature)
    # Send Request for New Order
    response, status_code = common.api_request("POST", request_header, "/v1/order/new")

    response = response.json()
    LOGGER.info("The response for request {}-{} is {}".format(type, side, response))

    # Validate Response of New Order Request
    assert int(status_code) == status_code, "Incorrect status code"
    assert response["side"] == side, (
        "Incorrect value for side but found: '" + response["side"] + "'"
    )
    assert response["symbol"] == symbol.lower(), (
        "Incorrect value for symbol field but found: '" + response["symbol"] + "'"
    )
    assert response["options"] == options, (
        "Incorrect value for options field but found: '" + response["options"] + "'"
    )
    assert response["original_amount"] == amount, (
        "Incorrect value for amount field but found: '"
        + response["original_amount"]
        + "'"
    )
    assert response["exchange"] == "gemini", (
        "Expected gemini for exchange but found: '" + response["exchange"] + "'"
    )
    if type == "exchange limit":
        assert response["type"] == type
    else:
        assert response["type"] == "stop-limit"
    if bool(response["is_hidden"]) is True:
        raise ValueError("Incorrect boolean Value for is_hidden field")
    if bool(response["was_forced"]) is True:
        raise ValueError("Incorrect boolean Value for was_forced field")
    # validate Options Value
    if (
        options == ["maker-or-cancel"]
        or options == ["immediate-or-cancel"]
        or options == ["fill-or-kill"]
        or options == ["auction-only"]
    ):
        assert response["options"] == options, "Incorrect Options value in Response"

    if response["is_cancelled"] is False:
        order_id = response["order_id"]
        cancel_response, status_code = common.cancel_order(order_id)
        LOGGER.info(cancel_response)
