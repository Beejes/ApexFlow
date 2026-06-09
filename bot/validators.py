"""
Input Validation Module
Validates user input for trading orders
"""

import re
from typing import Tuple
from .logging_config import LoggerConfig

logger = LoggerConfig.get_logger(__name__)


class ValidationError(Exception):
    """Custom exception for validation errors"""
    pass


class InputValidator:
    """Validates trading order inputs"""

    VALID_SIDES = {"BUY", "SELL"}
    VALID_ORDER_TYPES = {"MARKET", "LIMIT"}
    # Basic symbol pattern: uppercase letters and numbers, ends with USDT
    SYMBOL_PATTERN = re.compile(r"^[A-Z0-9]{1,10}USDT$")

    @staticmethod
    def validate_symbol(symbol: str) -> str:
        """
        Validate trading pair symbol
        
        Args:
            symbol: Trading pair (e.g., BTCUSDT)
            
        Returns:
            Validated symbol (uppercase)
            
        Raises:
            ValidationError: If symbol is invalid
        """
        symbol = symbol.upper().strip()
        
        if not symbol:
            raise ValidationError("Symbol cannot be empty")
        
        if not InputValidator.SYMBOL_PATTERN.match(symbol):
            raise ValidationError(
                f"Invalid symbol format: '{symbol}'. "
                f"Expected format: e.g., BTCUSDT, ETHUSDT"
            )
        
        logger.info(f"Symbol validated: {symbol}")
        return symbol

    @staticmethod
    def validate_side(side: str) -> str:
        """
        Validate order side (BUY/SELL)
        
        Args:
            side: Order side
            
        Returns:
            Validated side (uppercase)
            
        Raises:
            ValidationError: If side is invalid
        """
        side = side.upper().strip()
        
        if side not in InputValidator.VALID_SIDES:
            raise ValidationError(
                f"Invalid side: '{side}'. "
                f"Must be one of: {', '.join(InputValidator.VALID_SIDES)}"
            )
        
        logger.info(f"Side validated: {side}")
        return side

    @staticmethod
    def validate_order_type(order_type: str) -> str:
        """
        Validate order type
        
        Args:
            order_type: Order type (MARKET or LIMIT)
            
        Returns:
            Validated order type (uppercase)
            
        Raises:
            ValidationError: If order type is invalid
        """
        order_type = order_type.upper().strip()
        
        if order_type not in InputValidator.VALID_ORDER_TYPES:
            raise ValidationError(
                f"Invalid order type: '{order_type}'. "
                f"Must be one of: {', '.join(InputValidator.VALID_ORDER_TYPES)}"
            )
        
        logger.info(f"Order type validated: {order_type}")
        return order_type

    @staticmethod
    def validate_quantity(quantity: str) -> float:
        """
        Validate order quantity
        
        Args:
            quantity: Order quantity as string
            
        Returns:
            Validated quantity as float
            
        Raises:
            ValidationError: If quantity is invalid
        """
        try:
            qty = float(quantity)
        except ValueError:
            raise ValidationError(
                f"Invalid quantity: '{quantity}'. Must be a valid number"
            )
        
        if qty <= 0:
            raise ValidationError(
                f"Invalid quantity: {qty}. Quantity must be greater than 0"
            )
        
        logger.info(f"Quantity validated: {qty}")
        return qty

    @staticmethod
    def validate_price(price: str, order_type: str) -> float:
        """
        Validate order price
        
        Args:
            price: Order price as string
            order_type: Order type (MARKET or LIMIT)
            
        Returns:
            Validated price as float
            
        Raises:
            ValidationError: If price is invalid
        """
        if order_type == "MARKET":
            if price is not None and price.strip():
                raise ValidationError(
                    "Price should not be specified for MARKET orders"
                )
            logger.info("MARKET order - price not required")
            return None

        # For LIMIT orders, price is required
        if not price or not price.strip():
            raise ValidationError(
                "Price is required for LIMIT orders"
            )

        try:
            price_val = float(price)
        except ValueError:
            raise ValidationError(
                f"Invalid price: '{price}'. Must be a valid number"
            )

        if price_val <= 0:
            raise ValidationError(
                f"Invalid price: {price_val}. Price must be greater than 0"
            )

        logger.info(f"Price validated: {price_val}")
        return price_val

    @classmethod
    def validate_all(
        cls,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str = None
    ) -> Tuple[str, str, str, float, float]:
        """
        Validate all order parameters at once
        
        Args:
            symbol: Trading pair
            side: BUY or SELL
            order_type: MARKET or LIMIT
            quantity: Order quantity
            price: Order price (optional for MARKET)
            
        Returns:
            Tuple of validated parameters
            
        Raises:
            ValidationError: If any parameter is invalid
        """
        validated_symbol = cls.validate_symbol(symbol)
        validated_side = cls.validate_side(side)
        validated_order_type = cls.validate_order_type(order_type)
        validated_quantity = cls.validate_quantity(quantity)
        validated_price = cls.validate_price(price, validated_order_type)

        return (
            validated_symbol,
            validated_side,
            validated_order_type,
            validated_quantity,
            validated_price
        )
