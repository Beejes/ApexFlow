"""
CLI Module
Command-line interface for the trading bot
"""

import sys
import os
from pathlib import Path
import click
from dotenv import load_dotenv
from bot.client import BinanceClient, APIError
from bot.orders import OrderManager
from bot.validators import ValidationError
from bot.logging_config import LoggerConfig

logger = LoggerConfig.get_logger(__name__)

# Load environment variables from .env file
load_dotenv()


class TradingBotCLI:
    """Main CLI class for trading bot"""

    def __init__(self):
        """Initialize CLI with API credentials"""
        self.api_key = os.getenv("BINANCE_API_KEY")
        self.api_secret = os.getenv("BINANCE_API_SECRET")

        if not self.api_key or not self.api_secret:
            raise ValueError(
                "API credentials not found. Please set BINANCE_API_KEY and "
                "BINANCE_API_SECRET environment variables or create a .env file"
            )

        try:
            self.client = BinanceClient(self.api_key, self.api_secret)
            self.order_manager = OrderManager(self.client)
        except Exception as e:
            logger.error(f"Failed to initialize Binance client: {str(e)}")
            raise

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str = None
    ) -> None:
        """
        Place an order and display results
        
        Args:
            symbol: Trading pair
            side: BUY or SELL
            order_type: MARKET or LIMIT
            quantity: Order quantity
            price: Price (optional for MARKET)
        """
        try:
            # Display order summary
            qty_float = float(quantity)
            price_float = float(price) if price else None
            
            click.echo(
                self.order_manager.format_order_display(
                    symbol, side, order_type, qty_float, price_float
                )
            )

            # Place the order
            click.echo("⏳ Placing order...")
            response = self.order_manager.validate_and_place_order(
                symbol, side, order_type, quantity, price
            )

            # Display response
            click.echo(click.style("✅ Order placed successfully!", fg="green", bold=True))
            click.echo(self.order_manager.format_response_display(response))

            # Display raw response for detailed info
            click.echo("\n📋 Full Response:")
            for key, value in response.items():
                click.echo(f"  {key}: {value}")

            logger.info(f"Order placed successfully: {response}")

        except ValidationError as e:
            click.echo(click.style(f"❌ Validation Error: {str(e)}", fg="red", bold=True))
            logger.error(f"Validation error: {str(e)}")
            sys.exit(1)

        except APIError as e:
            click.echo(click.style(f"❌ API Error: {str(e)}", fg="red", bold=True))
            logger.error(f"API error: {str(e)}")
            sys.exit(1)

        except Exception as e:
            click.echo(click.style(f"❌ Error: {str(e)}", fg="red", bold=True))
            logger.error(f"Unexpected error: {str(e)}")
            sys.exit(1)

    def show_account_info(self) -> None:
        """Display account information"""
        try:
            click.echo("⏳ Fetching account information...")
            account_info = self.order_manager.get_account_info()

            click.echo(click.style("\n📊 Account Information:", fg="cyan", bold=True))
            
            if "assets" in account_info:
                click.echo(f"  Available Assets: {len(account_info['assets'])}")
                
                # Show USDT balance
                for asset in account_info["assets"]:
                    if asset["asset"] == "USDT":
                        wallet_balance = float(asset.get("walletBalance", 0))
                        unrealized_profit = float(asset.get("unrealizedProfit", 0))
                        click.echo(f"  USDT Wallet Balance: {wallet_balance:.2f}")
                        click.echo(f"  Unrealized Profit: {unrealized_profit:.2f}")
                        break

            logger.info("Account info retrieved successfully")

        except APIError as e:
            click.echo(click.style(f"❌ Failed to fetch account info: {str(e)}", fg="red"))
            logger.error(f"Failed to fetch account info: {str(e)}")
            sys.exit(1)


@click.group()
def cli():
    """
    Trading Bot CLI - Place orders on Binance Futures Testnet
    
    Examples:
        # Place a market buy order
        python cli.py order --symbol BTCUSDT --side BUY --type MARKET --qty 0.01
        
        # Place a limit sell order
        python cli.py order --symbol ETHUSDT --side SELL --type LIMIT --qty 1 --price 2000
    """
    pass


@cli.command()
@click.option(
    "--symbol",
    prompt="Trading pair (e.g., BTCUSDT)",
    help="Trading symbol (must end with USDT)",
    required=True
)
@click.option(
    "--side",
    prompt="Order side (BUY/SELL)",
    type=click.Choice(["BUY", "SELL"], case_sensitive=False),
    help="BUY or SELL",
    required=True
)
@click.option(
    "--type",
    prompt="Order type (MARKET/LIMIT)",
    type=click.Choice(["MARKET", "LIMIT"], case_sensitive=False),
    help="MARKET or LIMIT",
    required=True
)
@click.option(
    "--qty",
    prompt="Quantity",
    help="Order quantity",
    required=True
)
@click.option(
    "--price",
    prompt="Price (leave blank for MARKET orders)",
    default="",
    help="Price (required for LIMIT orders)",
)
def order(symbol, side, type, qty, price):
    """Place a new order on Binance Futures Testnet"""
    try:
        bot = TradingBotCLI()
        bot.place_order(symbol, side, type, qty, price if price.strip() else None)
    except ValueError as e:
        click.echo(click.style(f"❌ Configuration Error: {str(e)}", fg="red", bold=True))
        sys.exit(1)


@cli.command()
def account():
    """Show account information"""
    try:
        bot = TradingBotCLI()
        bot.show_account_info()
    except ValueError as e:
        click.echo(click.style(f"❌ Configuration Error: {str(e)}", fg="red", bold=True))
        sys.exit(1)


@cli.command(name="interactive")
def interactive_mode():
    """Interactive mode with menu"""
    try:
        bot = TradingBotCLI()
        
        while True:
            click.echo("\n" + "="*40)
            click.echo("🤖 Trading Bot - Main Menu")
            click.echo("="*40)
            click.echo("1. Place Market Order")
            click.echo("2. Place Limit Order")
            click.echo("3. View Account Info")
            click.echo("4. Exit")
            click.echo("-"*40)
            
            choice = click.prompt("Select option", type=click.Choice(["1", "2", "3", "4"]))
            
            if choice == "1":
                symbol = click.prompt("Symbol (e.g., BTCUSDT)")
                side = click.prompt("Side (BUY/SELL)")
                qty = click.prompt("Quantity")
                bot.place_order(symbol, side, "MARKET", qty)
                
            elif choice == "2":
                symbol = click.prompt("Symbol (e.g., BTCUSDT)")
                side = click.prompt("Side (BUY/SELL)")
                qty = click.prompt("Quantity")
                price = click.prompt("Price")
                bot.place_order(symbol, side, "LIMIT", qty, price)
                
            elif choice == "3":
                bot.show_account_info()
                
            elif choice == "4":
                click.echo("\n👋 Goodbye!")
                break
                
    except ValueError as e:
        click.echo(click.style(f"❌ Configuration Error: {str(e)}", fg="red", bold=True))
        sys.exit(1)
    except KeyboardInterrupt:
        click.echo("\n\n👋 Interrupted by user")
        sys.exit(0)


if __name__ == "__main__":
    cli()
