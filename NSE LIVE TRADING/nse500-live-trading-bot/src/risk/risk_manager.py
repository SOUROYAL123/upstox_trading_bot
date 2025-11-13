class RiskManager:
    def __init__(self, max_risk_per_trade: float, account_balance: float):
        self.max_risk_per_trade = max_risk_per_trade
        self.account_balance = account_balance

    def calculate_position_size(self, entry_price: float, stop_loss_price: float) -> int:
        """Calculate the position size based on risk parameters."""
        risk_per_share = entry_price - stop_loss_price
        if risk_per_share <= 0:
            raise ValueError("Stop loss price must be lower than entry price for a buy order.")
        
        position_size = (self.account_balance * self.max_risk_per_trade) / risk_per_share
        return int(position_size)

    def assess_portfolio_risk(self, current_positions: dict) -> float:
        """Assess the total risk of the current portfolio."""
        total_risk = 0.0
        for symbol, position in current_positions.items():
            total_risk += position['quantity'] * (position['entry_price'] - position['stop_loss'])
        
        return total_risk

    def is_within_risk_tolerance(self, current_positions: dict) -> bool:
        """Check if the current portfolio risk is within acceptable limits."""
        total_risk = self.assess_portfolio_risk(current_positions)
        return total_risk <= (self.account_balance * self.max_risk_per_trade)