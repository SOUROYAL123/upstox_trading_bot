from setuptools import setup, find_packages

setup(
    name="nse500-live-trading-bot",
    version="0.1.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="A live trading bot for NSE500 stocks using various trading strategies.",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "numpy",
        "pandas",
        "requests",
        "python-dotenv",
        "sqlite3",
        "matplotlib",  # Optional: for plotting
        # Add other dependencies as needed
    ],
    entry_points={
        "console_scripts": [
            "nse500-bot=main:main",  # Adjust the entry point as necessary
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires='>=3.6',
)