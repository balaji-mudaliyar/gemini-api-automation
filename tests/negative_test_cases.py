import logging
import common
import pytest

LOGGER = logging.getLogger(__name__)

ErrorMsg1 = "Invalid quantity for symbol"
ErrorMsg2 = "Invalid side for symbol"
ErrorMsg3 = "Invalid price for symbol"
ErrorMsg4 = "Received unsupported symbol"
ErrorMsg5 = "Order was missing required field 'symbol' with supported values"
ErrorMsg6 = "Order for symbol ETHUSD was missing required field 'side' with supported values ['buy', 'sell']"
ErrorMsg7 = (
    "Price: $3,700.00 must be within 50% of Stop Price: $2,000.00 for Stop Limit Orders"
)
ErrorMsg8 = "Invalid stop price for symbol BTCUSD: 0"
ErrorMsg9 = "Stop Price: $9,000.00 must be lower than Price: $3,700.00 for Stop Limit buy Orders"
ErrorMsg10 = "Stop Price: $2,000.00 must be greater than Price: $3,700.00 for Stop Limit sell Orders"
ErrorMsg11 = "Invalid quantity for symbol BTCUSD: 20000000"

common.init()


@pytest.mark.parametrize(
    "symbol,  type, amount, price, side, options, stop_price, status_code, error_msg ",
    [
        ("BTCUSD", "exchange limit", "0", "valid", "buy", [], None, 400, ErrorMsg1),
        ("BTCUSD", "exchange limit", "1", "valid", "", [], None, 400, ErrorMsg2),
        ("BTCUSD", "exchange limit", "1", "0", "buy", [], None, 400, ErrorMsg3),
        ("UTTTTT", "exchange limit", "1", "50000", "sell", [], None, 400, ErrorMsg4),
        (None, "exchange limit", "1", "50000", "sell", [], None, 400, ErrorMsg5),
        ("ETHUSD", "exchange limit", None, "50000", "sell", [], None, 400, ErrorMsg1),
        ("ETHUSD", "exchange limit", "1", None, "sell", [], None, 400, ErrorMsg3),
        ("ETHUSD", "exchange limit", "1", "valid", None, [], None, 400, ErrorMsg6),
        (
            "ETHUSD",
            "exchange stop limit",
            "1",
            "3700",
            "buy",
            [],
            "2000",
            400,
            ErrorMsg7,
        ),
        ("BTCUSD", "exchange stop limit", "1", "valid", "buy", [], "0", 400, ErrorMsg8),
        (
            "ETHUSD",
            "exchange stop limit",
            "1",
            "3700",
            "buy",
            [],
            "9000",
            400,
            ErrorMsg9,
        ),
        (
            "ETHUSD",
            "exchange stop limit",
            "1",
            "3700",
            "sell",
            [],
            "2000",
            400,
            ErrorMsg10,
        ),
        (
            "BTCUSD",
            "exchange limit",
            "20000000",
            "valid",
            "buy",
            [],
            None,
            400,
            ErrorMsg11,
        ),
    ],
    ids=(
        "InvalidQuantity",
        "InvalidSide",
        "InvalidPrice",
        "InvalidSymbol",
        "MissingSymbol",
        "InvalidQuantity(None)",
        "InvalidPrice(None)",
        "MissingSide",
        "InvalidStopPriceRatio",
        "InvalidStopPrice",
        "InvalidStopPriceBuy",
        "InvalidStopPriceSell",
        "InvalidQuantity(20MillionBTC)",
    ),
)
def test_incorrect_payload(
    symbol, amount, price, side, type, options, stop_price, status_code, error_msg
):
    # Create Payload for request
    payload = common.create_new_order_payload(
        symbol, amount, price, side, type, options
    )

    if type == "exchange stop limit":
        payload["stop_price"] = stop_price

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
    assert error_msg in response["message"], "Incorrect error message in response"


def test_endpoint_mismatch():
    payload_nonce = common.get_payload_nonce()
    # Create Payload for request
    incorrect_payload = {
        "nonce": str(payload_nonce),
        "symbol": "ETHUSD",
        "amount": "1",
        "side": "buy",
        "type": "exchange limit",
        "options": [],
        "price": "54000",
    }
    # Create Signature
    signature, b64 = common.create_signature(incorrect_payload, "Valid")
    # Create Header
    request_header = common.create_request_header("Valid", b64, signature)
    # Send Request for New Order
    response, status_code = common.api_request("POST", request_header, "/v1/order/new")
    response = response.json()
    # Validate Response of New Order Request
    assert int(status_code) == 400, "Incorrect status code. Expected 400"
    assert "EndpointMismatch" in response["message"], "Incorrect Error Message"


def test_invalid_header():
    # Send Request for New Order
    response, status_code = common.api_request("POST", None, "/v1/order/new")
    response = response.json()
    # Validate Response of New Order Request
    assert int(status_code) == 400, "Incorrect status code. Expected 400"
    assert (
        "Must provide 'X-GEMINI-APIKEY' header" in response["message"]
    ), "Incorrect Error Message"
