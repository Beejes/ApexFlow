"""
Demo Script - Shows how to use the trading bot programmatically
This demonstrates the API without requiring live Binance API calls
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from bot.validators import InputValidator, ValidationError
from bot.logging_config import LoggerConfig

logger = LoggerConfig.get_logger(__name__)


def demo_validation():
    """Demonstrate input validation"""
    print("\n" + "="*50)
    print("DEMO: Input Validation")
    print("="*50)

    test_cases = [
        {
            "name": "Valid MARKET BUY Order",
            "symbol": "BTCUSDT",
            "side": "BUY",
            "order_type": "MARKET",
            "quantity": "0.01",
            "price": None,
            "should_pass": True,
        },
        {
            "name": "Valid LIMIT SELL Order",
            "symbol": "ETHUSDT",
            "side": "SELL",
            "order_type": "LIMIT",
            "quantity": "1.5",
            "price": "2000",
            "should_pass": True,
        },
        {
            "name": "Invalid Symbol (no USDT)",
            "symbol": "BTC",
            "side": "BUY",
            "order_type": "MARKET",
            "quantity": "0.01",
            "price": None,
            "should_pass": False,
        },
        {
            "name": "Invalid Side",
            "symbol": "BTCUSDT",
            "side": "INVALID",
            "order_type": "MARKET",
            "quantity": "0.01",
            "price": None,
            "should_pass": False,
        },
        {
            "name": "Negative Quantity",
            "symbol": "BTCUSDT",
            "side": "BUY",
            "order_type": "MARKET",
            "quantity": "-0.01",
            "price": None,
            "should_pass": False,
        },
        {
            "name": "LIMIT Order without Price",
            "symbol": "BTCUSDT",
            "side": "BUY",
            "order_type": "LIMIT",
            "quantity": "0.01",
            "price": None,
            "should_pass": False,
        },
    ]

    for test in test_cases:
        try:
            result = InputValidator.validate_all(
                test["symbol"],
                test["side"],
                test["order_type"],
                test["quantity"],
                test["price"],
            )
            if test["should_pass"]:
                print(f"✅ PASS: {test['name']}")
                print(f"   Result: {result}")
            else:
                print(f"❌ FAIL: {test['name']} (should have failed)")

        except ValidationError as e:
            if not test["should_pass"]:
                print(f"✅ PASS: {test['name']} (correctly rejected)")
                print(f"   Error: {str(e)}")
            else:
                print(f"❌ FAIL: {test['name']}")
                print(f"   Error: {str(e)}")

    logger.info("Validation demo completed")


def demo_order_formatting():
    """Demonstrate order display formatting"""
    print("\n" + "="*50)
    print("DEMO: Order Display Formatting")
    print("="*50)

    from bot.orders import OrderManager
    from bot.client import BinanceClient

    # Create dummy client (won't actually connect)
    dummy_client = BinanceClient("dummy_key", "dummy_secret")
    order_manager = OrderManager(dummy_client)

    # Demo order request
    print("\nOrder Request Summary:")
    summary = order_manager.format_order_display(
        symbol="BTCUSDT",
        side="BUY",
        order_type="MARKET",
        quantity=0.01,
        price=None,
    )
    print(summary)

    # Demo order response
    print("\nOrder Response Display:")
    mock_response = {
        "orderId": 3332654455,
        "status": "FILLED",
        "executedQty": "0.01",
        "avgPrice": "43250.50",
        "symbol": "BTCUSDT",
        "side": "BUY",
        "type": "MARKET",
    }
    display = order_manager.format_response_display(mock_response)
    print(display)

    logger.info("Order formatting demo completed")


def demo_symbol_validation():
    """Demonstrate symbol validation with various inputs"""
    print("\n" + "="*50)
    print("DEMO: Symbol Validation Examples")
    print("="*50)

    symbols_to_test = [
        "BTCUSDT",
        "ETHUSDT",
        "BNBUSDT",
        "XRPUSDT",
        "SOLUSDT",
        "btcusdt",  # lowercase - should be converted
        "BTC",  # missing USDT
        "BTCUSD",  # wrong suffix
        "",  # empty
    ]

    for symbol in symbols_to_test:
        try:
            validated = InputValidator.validate_symbol(symbol)
            print(f"✅ '{symbol}' → '{validated}'")
        except ValidationError as e:
            print(f"❌ '{symbol}' → Error: {str(e)}")

    logger.info("Symbol validation demo completed")


def main():
    """Run all demos"""
    print("\n" + "="*70)
    print("TRADING BOT - VALIDATION & FORMATTING DEMO")
    print("="*70)
    print("\nThis demo shows the bot's core functionality:")
    print("1. Input validation for trading parameters")
    print("2. Order display formatting")
    print("3. Symbol validation with various inputs")
    print("\nAll operations are logged to: logs/")

    try:
        demo_symbol_validation()
        demo_validation()
        demo_order_formatting()

        print("\n" + "="*70)
        print("✅ DEMO COMPLETED SUCCESSFULLY")
        print("="*70)
        print("\nNext steps:")
        print("1. Set up your API credentials in .env file")
        print("2. Run: python cli.py order --help")
        print("3. Place your first order!")
        print("\n📝 Check logs/ directory for detailed operation logs")

    except Exception as e:
        print(f"\n❌ Demo failed: {str(e)}")
        logger.error(f"Demo failed: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
