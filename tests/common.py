import logging
import os
import random

import requests
import json
import base64
import hmac
import hashlib
import datetime, time
from dotenv import load_dotenv

CONNECTION_TIMEOUT = 10
READ_TIMEOUT = 10


# Read .env Files
def init():
    if os.getenv("ENV") != "Sandbox":
        load_dotenv("env/config.env")


def get_payload_nonce():
    time.sleep(1)
    t = datetime.datetime.now()
    payload_nonce = str(int(time.mktime(t.timetuple()) * 1000))
    return payload_nonce


def create_new_order_payload(symbol, amount, price, side, type, options):
    # Get price for trading pair
    if price == "valid":
        price = get_price(symbol)
        if price is None:
            raise ValueError('symbol not found in PriceFeeds Endpoint')
    else:
        price = price

    payload = {
        "request": "/v1/order/new",
        "nonce": get_payload_nonce(),
        "symbol": symbol,
        "amount": amount,
        "price": price,
        "side": side,
        "type": type,
        "options": options,
        "stop_price": None,
    }

    if type == "exchange stop limit":
        payload["stop_price"] = price

    return payload


def create_signature(payload, gemini_api_secret):
    if gemini_api_secret == "Valid":
        gemini_api_secret = "184UHkCXafv6t1hGUoeWFhtPXqe".encode()
    else:
        gemini_api_secret = "invalid_value".encode()
    # Encode Payload
    encoded_payload = json.dumps(payload).encode()
    b64 = base64.b64encode(encoded_payload)
    signature = hmac.new(gemini_api_secret, b64, hashlib.sha384).hexdigest()
    return signature, b64


def create_request_header(gemini_api_key, b64, signature):
    if gemini_api_key == "Valid":
        gemini_api_key = "account-dGZg29VEBusRCrH3jYoW"
    else:
        gemini_api_key = "invalid_value"
    request_header = {
        'Content-Type': "text/plain",
        'Content-Length': "0",
        'X-GEMINI-APIKEY': gemini_api_key,
        'X-GEMINI-PAYLOAD': b64,
        'X-GEMINI-SIGNATURE': signature,
        'Cache-Control': "no-cache"
    }
    return request_header


def api_request(request_type, headers, endpoint):
    url = os.getenv("URL")
    url = url + endpoint
    try:
        response = requests.request(
            request_type,
            url,
            headers=headers,
            data=None,
            timeout=(CONNECTION_TIMEOUT, READ_TIMEOUT),
        )
        return response, response.status_code
    except requests.exceptions.Timeout as error:
        logging.error({"message": error})
        raise Exception(error)


def get_price(symbol):
    url = os.getenv("URL")
    endpoint = "/v1/pricefeed"
    url = url + endpoint
    response = requests.get(url)
    price_feeds = response.json()
    for price_feed in price_feeds:
        if price_feed['pair'] == symbol:
            return price_feed['price']


def cancel_order(order_id):
    endpoint = "/v1/order/cancel"
    payload = {"request": endpoint,
               "nonce": get_payload_nonce(),
               "order_id": order_id
               }
    # Create Signature
    signature, b64 = create_signature(payload, "Valid")
    # Create Header
    request_header = create_request_header("Valid", b64, signature)
    return api_request("POST", request_header, endpoint)
