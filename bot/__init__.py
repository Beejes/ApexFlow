"""
Trading Bot Package
A clean, modular trading bot for Binance Futures Testnet
"""

__version__ = "1.0.0"
__author__ = "Trading Bot Developer"

from .client import BinanceClient
from .orders import OrderManager
from .validators import InputValidator

__all__ = ["BinanceClient", "OrderManager", "InputValidator"]
