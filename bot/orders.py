"""
Order Management Module
Handles order placement and response formatting
"""

from typing import Dict, Any, Optional
from .client import BinanceClient, APIError
from .validators import InputValidator, ValidationError
from .logging_config import LoggerConfig

logger = LoggerConfig.get_logger(__name__)


class OrderManager:
    """Manages trading orders"""

    def __init__(self, binance_client: BinanceClient):
        """
        Initialize OrderManager
        
        Args:
            binance_client: Configured BinanceClient instance
        """
        self.client = binance_client
        logger.info("OrderManager initialized")

    def validate_and_place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Validate inputs and place order
        
        Args:
            symbol: Trading pair
            side: BUY or SELL
            order_type: MARKET or LIMIT
            quantity: Order quantity
            price: Price (required for LIMIT)
            
        Returns:
            Order response with formatted details
            
        Raises:
            ValidationError: If input validation fails
            APIError: If order placement fails
        """
        try:
            # Validate all inputs
            (
                validated_symbol,
                validated_side,
                validated_order_type,
                validated_quantity,
                validated_price
            ) = InputValidator.validate_all(
                symbol, side, order_type, quantity, price
            )

            # Place the order
            order_response = self.client.place_order(
                symbol=validated_symbol,
                side=validated_side,
                order_type=validated_order_type,
                quantity=validated_quantity,
                price=validated_price
            )

            # Format and return response
            return self._format_order_response(order_response)

        except ValidationError as e:
            logger.error(f"Validation error: {str(e)}")
            raise
        except APIError as e:
            logger.error(f"API error: {str(e)}")
            raise

    def _format_order_response(self, response: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format API response for display
        
        Args:
            response: Raw API response
            
        Returns:
            Formatted response
        """
        formatted = {
            "success": True,
            "orderId": response.get("orderId"),
            "symbol": response.get("symbol"),
            "side": response.get("side"),
            "type": response.get("type"),
            "status": response.get("status"),
            "quantity": response.get("origQty"),
            "price": response.get("price") if response.get("price") else "N/A (Market Order)",
            "executedQty": response.get("executedQty", "0"),
            "avgPrice": response.get("avgPrice") if response.get("avgPrice") else "N/A",
            "clientOrderId": response.get("clientOrderId"),
            "transactTime": response.get("transactTime"),
        }
        return formatted

    def format_order_display(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None
    ) -> str:
        """
        Format order request summary for display
        
        Args:
            symbol: Trading pair
            side: Order side
            order_type: Order type
            quantity: Order quantity
            price: Order price
            
        Returns:
            Formatted summary string
        """
        price_display = f"{price} USDT" if price else "Market Price"
        
        summary = f"""
╔════════════════════════════════════════╗
║          ORDER REQUEST SUMMARY          ║
╠════════════════════════════════════════╣
║ Symbol:      {symbol:<26} ║
║ Side:        {side:<26} ║
║ Order Type:  {order_type:<26} ║
║ Quantity:    {str(quantity):<26} ║
║ Price:       {price_display:<26} ║
╚════════════════════════════════════════╝
"""
        return summary

    def format_response_display(self, response: Dict[str, Any]) -> str:
        """
        Format order response for display
        
        Args:
            response: Formatted order response
            
        Returns:
            Formatted display string
        """
        order_id = response.get("orderId", "N/A")
        status = response.get("status", "UNKNOWN")
        executed_qty = response.get("executedQty", "0")
        avg_price = response.get("avgPrice", "N/A")

        display = f"""
╔════════════════════════════════════════╗
║          ORDER RESPONSE DETAILS         ║
╠════════════════════════════════════════╣
║ Order ID:        {str(order_id):<22} ║
║ Status:          {status:<22} ║
║ Executed Qty:    {str(executed_qty):<22} ║
║ Average Price:   {str(avg_price):<22} ║
╚════════════════════════════════════════╝
"""
        return display

    def get_account_info(self) -> Dict[str, Any]:
        """
        Get account information
        
        Returns:
            Account details
        """
        return self.client.get_account_info()

    def cancel_order(
        self,
        symbol: str,
        order_id: Optional[int] = None,
        orig_client_order_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Cancel an order
        
        Args:
            symbol: Trading pair
            order_id: Order ID
            orig_client_order_id: Original client order ID
            
        Returns:
            Cancellation response
        """
        return self.client.cancel_order(symbol, order_id, orig_client_order_id)

    def get_open_orders(self, symbol: Optional[str] = None) -> list:
        """
        Get open orders
        
        Args:
            symbol: Optional - filter by symbol
            
        Returns:
            List of open orders
        """
        return self.client.get_open_orders(symbol)
