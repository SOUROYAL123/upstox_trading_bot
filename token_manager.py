#!/usr/bin/env python3
"""
Token management system for Upstox API
"""
import os
import json
from pathlib import Path
from datetime import datetime, timedelta

class TokenManager:
    def __init__(self):
        self.token_file = Path(__file__).parent / "data" / "token_data.json"
        self.token_file.parent.mkdir(exist_ok=True)
        self.token_data = self._load_token_data()
    
    def _load_token_data(self):
        """Load token data from file"""
        if self.token_file.exists():
            try:
                with open(self.token_file, "r") as f:
                    return json.load(f)
            except:
                pass
        return {
            "access_token": os.getenv("UPSTOX_ACCESS_TOKEN", ""),
            "refresh_token": "",
            "expiry": "",
            "last_updated": ""
        }
    
    def save_token_data(self):
        """Save token data to file"""
        self.token_data["last_updated"] = datetime.now().isoformat()
        with open(self.token_file, "w") as f:
            json.dump(self.token_data, f, indent=2)
    
    def get_access_token(self):
        """Get the current access token"""
        return self.token_data.get("access_token", "")
    
    def set_access_token(self, token):
        """Set a new access token"""
        self.token_data["access_token"] = token
        self.token_data["expiry"] = (datetime.now() + timedelta(hours=23)).isoformat()
        self.save_token_data()
    
    def is_token_valid(self):
        """Check if token is valid and not expired"""
        if not self.token_data.get("access_token"):
            return False
        
        expiry = self.token_data.get("expiry", "")
        if not expiry:
            return False
        
        try:
            expiry_dt = datetime.fromisoformat(expiry)
            return datetime.now() < expiry_dt
        except:
            return False

# Create global instance
token_manager = TokenManager()

def get_token():
    """Get the current access token"""
    return token_manager.get_access_token()

def set_token(token):
    """Set a new access token"""
    token_manager.set_access_token(token)