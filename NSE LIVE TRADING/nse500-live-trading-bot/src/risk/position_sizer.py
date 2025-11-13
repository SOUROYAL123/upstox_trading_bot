class PositionSizer:
    def __init__(self, account_balance: float, risk_tolerance: float):
        self.account_balance = account_balance
        self.risk_tolerance = risk_tolerance

    def calculate_position_size(self, entry_price: float, stop_loss_price: float) -> int:
        """Calculate the position size based on account balance and risk tolerance."""
        risk_per_trade = self.account_balance * (self.risk_tolerance / 100)
        risk_per_share = entry_price - stop_loss_price
        
        if risk_per_share <= 0:
            raise ValueError("Stop loss price must be lower than entry price for a buy order.")
        
        position_size = risk_per_trade / risk_per_share
        return int(position_size)

    def update_account_balance(self, new_balance: float):
        """Update the account balance."""
        self.account_balance = new_balance

    def update_risk_tolerance(self, new_risk_tolerance: float):
        """Update the risk tolerance percentage."""
        self.risk_tolerance = new_risk_tolerance