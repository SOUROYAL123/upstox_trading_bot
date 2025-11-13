def get_api_client(api_name: str):
    """Get the appropriate API client based on the provided name."""
    if api_name == "upstox":
        from src.api.upstox_client import UpstoxClient
        return UpstoxClient()
    elif api_name == "zerodha":
        from src.api.zerodha_client import ZerodhaClient
        return ZerodhaClient()
    else:
        raise ValueError(f"Unknown API client: {api_name}")

def format_trade_signal(signal):
    """Format a trade signal for logging or notifications."""
    return f"{signal.action.value} {signal.symbol} at ₹{signal.entry_price:.2f} (Confidence: {signal.confidence:.2f})"

def calculate_position_size(account_balance: float, risk_percent: float, entry_price: float) -> int:
    """Calculate the position size based on account balance and risk parameters."""
    risk_amount = account_balance * (risk_percent / 100)
    position_size = int(risk_amount / entry_price)
    return max(1, position_size)  # Ensure at least one unit is traded

def log_trade_execution(signal, result):
    """Log the execution of a trade."""
    if result['success']:
        print(f"Trade executed: {format_trade_signal(signal)}")
    else:
        print(f"Trade failed: {result.get('error', 'Unknown error')}")