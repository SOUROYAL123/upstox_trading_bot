#!/usr/bin/env python3
"""
Account and Margin Manager for Upstox Trading
Tracks account balance, margins, and position limits
"""

import logging
import json
import threading
import time
from typing import Dict, Any, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class AccountManager:
    """Manages account information, balance, and margin calculations"""
    
    def __init__(self, api_client):
        self.api_client = api_client
        self.lock = threading.RLock()
        self.account_info = {}
        self.margin_info = {}
        self.last_update_time = None
        self.update_interval = 300  # 5 minutes in seconds
        
        # Initialize account data
        self.update_account_info()
    
    def update_account_info(self) -> bool:
        """Update account information from API"""
        with self.lock:
            try:
                # Check if update is needed
                current_time = datetime.now()
                if (self.last_update_time and 
                    (current_time - self.last_update_time).total_seconds() < self.update_interval):
                    return True  # Use cached data
                
                # Get account balance and margins
                if not self.api_client.mock_mode:
                    balance_data = self.api_client.get_fund_limits()
                    margin_data = self.api_client.get_margin_required(instrument_tokens=[])
                    
                    if balance_data:
                        self.account_info = balance_data
                    if margin_data:
                        self.margin_info = margin_data
                else:
                    # Mock data for testing
                    self.account_info = {
                        'equity': {
                            'available_margin': 500000.0,
                            'used_margin': 125000.0,
                            'available_cash': 625000.0,
                            'opening_balance': 625000.0,
                            'payin_amount': 0.0,
                            'payout_amount': 0.0,
                            'span_margin': 0.0,
                            'adhoc_margin': 0.0,
                            'collateral': 0.0,
                            'notional_cash': 625000.0
                        }
                    }
                    
                    self.margin_info = {
                        'total': 0.0,
                        'breakdown': []
                    }
                
                self.last_update_time = current_time
                logger.info(f"Account information updated: Available margin ₹{self.get_available_margin():,.2f}")
                return True
                
            except Exception as e:
                logger.error(f"Failed to update account information: {e}")
                return False
    
    def get_available_margin(self) -> float:
        """Get available margin for trading"""
        with self.lock:
            self.update_account_info()
            try:
                return self.account_info.get('equity', {}).get('available_margin', 0.0)
            except Exception as e:
                logger.error(f"Error getting available margin: {e}")
                return 0.0
    
    def get_used_margin(self) -> float:
        """Get margin currently in use"""
        with self.lock:
            self.update_account_info()
            try:
                return self.account_info.get('equity', {}).get('used_margin', 0.0)
            except Exception as e:
                logger.error(f"Error getting used margin: {e}")
                return 0.0
    
    def get_margin_percentage_used(self) -> float:
        """Get percentage of margin currently in use"""
        available = self.get_available_margin()
        used = self.get_used_margin()
        
        if available + used <= 0:
            return 0.0
            
        return (used / (available + used)) * 100.0
    
    def calculate_margin_for_trade(self, instrument_key: str, quantity: int, 
                                  price: float, transaction_type: str) -> float:
        """Calculate margin required for a specific trade"""
        try:
            if not self.api_client.mock_mode:
                # Real margin calculation from API
                margin_data = self.api_client.get_margin_required(
                    instrument_tokens=[instrument_key],
                    transaction_type=transaction_type,
                    quantity=quantity,
                    price=price
                )
                
                if margin_data and 'total' in margin_data:
                    return margin_data['total']
            
            # Fallback or mock calculation (using 20% of trade value as estimate)
            trade_value = price * quantity
            estimated_margin = trade_value * 0.20  # 20% estimate
            
            return estimated_margin
        except Exception as e:
            logger.error(f"Error calculating margin: {e}")
            # Conservative fallback - 25% of trade value
            return price * quantity * 0.25
    
    def can_execute_trade(self, instrument_key: str, quantity: int, 
                         price: float, transaction_type: str) -> Dict[str, Any]:
        """Check if there is sufficient margin for a trade and return details"""
        available_margin = self.get_available_margin()
        required_margin = self.calculate_margin_for_trade(
            instrument_key, quantity, price, transaction_type
        )
        
        can_execute = available_margin >= required_margin
        margin_percent = (required_margin / available_margin * 100) if available_margin > 0 else 0
        
        return {
            "can_execute": can_execute,
            "available_margin": available_margin,
            "required_margin": required_margin,
            "margin_percent": margin_percent,
            "margin_remaining_after": available_margin - required_margin if can_execute else 0,
            "margin_deficit": required_margin - available_margin if not can_execute else 0
        }
    
    def get_account_summary(self) -> Dict[str, Any]:
        """Get a summary of account information for display"""
        with self.lock:
            self.update_account_info()
            
            equity = self.account_info.get('equity', {})
            
            return {
                "available_margin": equity.get('available_margin', 0.0),
                "used_margin": equity.get('used_margin', 0.0),
                "available_cash": equity.get('available_cash', 0.0),
                "margin_percentage": self.get_margin_percentage_used(),
                "collateral": equity.get('collateral', 0.0),
                "last_updated": self.last_update_time.strftime('%Y-%m-%d %H:%M:%S') if self.last_update_time else "Never",
            }