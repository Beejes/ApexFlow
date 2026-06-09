"""
Binance API Client Module
Handles all interactions with Binance Futures Testnet API
"""

import hmac
import hashlib
import time
import json
from typing import Dict, Optional, Any
from urllib.parse import urlencode
import requests
from .logging_config import LoggerConfig

logger = LoggerConfig.get_logger(__name__)


class APIError(Exception):
    """Custom exception for API errors"""
    pass


class BinanceClient:
    """Wrapper for Binance Futures Testnet API"""

    # Testnet URL
    BASE_URL = "https://testnet.binancefuture.com"

    # API Endpoints
    ENDPOINTS = {
        "account": "/fapi/v1/account",
        "order": "/fapi/v1/order",
        "openOrders": "/fapi/v1/openOrders",
    }

    def __init__(self, api_key: str, api_secret: str):
        """
        Initialize Binance client with API credentials
        
        Args:
            api_key: Binance API key
            api_secret: Binance API secret
        """
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded"
        })
        logger.info("Binance client initialized")

    def _get_signature(self, data: Dict[str, Any]) -> str:
        """
        Generate HMAC SHA256 signature for requests
        
        Args:
            data: Request parameters
            
        Returns:
            Signature string
        """
        query_string = urlencode(data)
        signature = hmac.new(
            self.api_secret.encode('utf-8'),
            query_string.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        return signature

    def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        signed: bool = False
    ) -> Dict[str, Any]:
        """
        Make HTTP request to Binance API
        
        Args:
            method: HTTP method (GET, POST, DELETE)
            endpoint: API endpoint
            params: Query/body parameters
            signed: Whether request needs signature
            
        Returns:
            JSON response from API
            
        Raises:
            APIError: If request fails
        """
        if params is None:
            params = {}

        # Add timestamp for signed requests
        if signed:
            params["timestamp"] = int(time.time() * 1000)
            params["signature"] = self._get_signature(params)

        url = f"{self.BASE_URL}{endpoint}"

        logger.debug(
            f"Sending {method} request to {endpoint} "
            f"with params: {params if not signed else 'SIGNED REQUEST'}"
        )

        try:
            if method == "POST":
                response = self.session.post(url, data=params)
            elif method == "GET":
                response = self.session.get(url, params=params)
            elif method == "DELETE":
                response = self.session.delete(url, data=params)
            else:
                raise APIError(f"Unsupported HTTP method: {method}")

            # Log request details
            logger.info(
                f"{method} {endpoint} - Status: {response.status_code}"
            )

            # Handle errors
            if response.status_code != 200:
                error_msg = f"API Error ({response.status_code}): {response.text}"
                logger.error(error_msg)
                raise APIError(error_msg)

            result = response.json()
            logger.debug(f"Response: {json.dumps(result, indent=2)}")
            return result

        except requests.RequestException as e:
            error_msg = f"Network error: {str(e)}"
            logger.error(error_msg)
            raise APIError(error_msg) from e
        except json.JSONDecodeError as e:
            error_msg = f"Failed to parse JSON response: {str(e)}"
            logger.error(error_msg)
            raise APIError(error_msg) from e

    def get_account_info(self) -> Dict[str, Any]:
        """
        Get account information
        
        Returns:
            Account details
        """
        logger.info("Fetching account information...")
        return self._request("GET", self.ENDPOINTS["account"], signed=True)

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Place an order on Binance Futures
        
        Args:
            symbol: Trading pair (e.g., BTCUSDT)
            side: BUY or SELL
            order_type: MARKET or LIMIT
            quantity: Order quantity
            price: Price (required for LIMIT orders)
            
        Returns:
            Order response with orderId, status, etc.
            
        Raises:
            APIError: If order placement fails
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity
        }

        # Add price for LIMIT orders
        if order_type == "LIMIT":
            if price is None:
                raise APIError("Price is required for LIMIT orders")
            params["price"] = price
            params["timeInForce"] = "GTC"  # Good-Till-Cancel

        logger.info(
            f"Placing {order_type} {side} order for {quantity} {symbol}"
        )

        try:
            response = self._request("POST", self.ENDPOINTS["order"], params, signed=True)
            logger.info(
                f"Order placed successfully. Order ID: {response.get('orderId')}"
            )
            return response
        except APIError as e:
            logger.error(f"Failed to place order: {str(e)}")
            raise

    def cancel_order(
        self,
        symbol: str,
        order_id: Optional[int] = None,
        orig_client_order_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Cancel an existing order
        
        Args:
            symbol: Trading pair
            order_id: Order ID (either this or orig_client_order_id is required)
            orig_client_order_id: Original client order ID
            
        Returns:
            Cancellation response
        """
        params = {"symbol": symbol}
        
        if order_id:
            params["orderId"] = order_id
        elif orig_client_order_id:
            params["origClientOrderId"] = orig_client_order_id
        else:
            raise APIError("Either orderId or origClientOrderId must be provided")

        logger.info(f"Cancelling order for {symbol}")
        return self._request("DELETE", self.ENDPOINTS["order"], params, signed=True)

    def get_open_orders(self, symbol: Optional[str] = None) -> list:
        """
        Get all open orders
        
        Args:
            symbol: Optional - filter by symbol
            
        Returns:
            List of open orders
        """
        params = {}
        if symbol:
            params["symbol"] = symbol

        logger.info("Fetching open orders...")
        return self._request("GET", self.ENDPOINTS["openOrders"], params, signed=True)

    def close(self):
        """Close the session"""
        self.session.close()
        logger.info("Binance client session closed")
