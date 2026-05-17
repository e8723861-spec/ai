"""
Setup script for Trading Bot
"""
from setuptools import setup, find_packages

setup(
    name="trading-bot",
    version="1.0.0",
    description="Advanced Python trading bot with RSI indicators and risk management",
    author="Trading Bot Dev",
    packages=find_packages(),
    install_requires=[
        "python-binance==1.0.17",
        "pandas==2.0.3",
        "numpy==1.24.3",
        "ta==0.10.2",
        "python-dotenv==1.0.0",
        "requests==2.31.0",
    ],
    python_requires=">=3.9",
    entry_points={
        "console_scripts": [
            "trading-bot=trading_bot:main",
        ],
    },
)
