#!/usr/bin/env python3
"""
PRODUCTION SECURITY MODULE
Enhanced security features for live trading bot
"""

import os
import hashlib
import base64
import secrets
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import ipaddress
import time
from functools import wraps
from typing import Dict, List, Optional
import logging

class ProductionSecurity:
    """Enhanced security for production trading environment"""
    
    def __init__(self):
        self.rate_limiter = {}
        self.failed_attempts = {}
        self.encryption_key = None
        self.allowed_ips = []
        self.setup_security()
    
    def setup_security(self):
        """Initialize security components"""
        try:
            # Load or generate encryption key
            self.encryption_key = self._get_or_create_encryption_key()
            
            # Load allowed IPs
            allowed_ips_str = os.getenv('ALLOWED_IPS', '127.0.0.1')
            self.allowed_ips = [ip.strip() for ip in allowed_ips_str.split(',')]
            
            print("✅ Security module initialized")
            
        except Exception as e:
            print(f"❌ Security initialization error: {e}")
            raise
    
    def _get_or_create_encryption_key(self) -> bytes:
        """Get or create encryption key"""
        key_env = os.getenv('ENCRYPTION_KEY')
        
        if key_env:
            # Use provided key
            key = key_env.encode()[:32].ljust(32, b'0')  # Ensure 32 bytes
        else:
            # Generate new key
            key = secrets.token_bytes(32)
            print("⚠️ Generated new encryption key - save this securely!")
            print(f"ENCRYPTION_KEY={base64.b64encode(key).decode()}")
        
        return key
    
    def encrypt_credentials(self, data: str) -> str:
        """Encrypt sensitive data"""
        try:
            f = Fernet(base64.urlsafe_b64encode(self.encryption_key))
            encrypted = f.encrypt(data.encode())
            return base64.b64encode(encrypted).decode()
        except Exception as e:
            print(f"❌ Encryption error: {e}")
            return data
    
    def decrypt_credentials(self, encrypted_data: str) -> str:
        """Decrypt sensitive data"""
        try:
            f = Fernet(base64.urlsafe_b64encode(self.encryption_key))
            decoded = base64.b64decode(encrypted_data.encode())
            decrypted = f.decrypt(decoded)
            return decrypted.decode()
        except Exception as e:
            print(f"❌ Decryption error: {e}")
            return encrypted_data
    
    def validate_ip_address(self, ip_address: str) -> bool:
        """Validate if IP is allowed"""
        if not self.allowed_ips or '0.0.0.0' in self.allowed_ips:
            return True  # Allow all if not configured
        
        try:
            client_ip = ipaddress.ip_address(ip_address)
            
            for allowed in self.allowed_ips:
                if '/' in allowed:
                    # Network range
                    if client_ip in ipaddress.ip_network(allowed, strict=False):
                        return True
                else:
                    # Single IP
                    if client_ip == ipaddress.ip_address(allowed):
                        return True
            
            print(f"🚨 Unauthorized IP access attempt: {ip_address}")
            return False
            
        except Exception as e:
            print(f"❌ IP validation error: {e}")
            return False
    
    def rate_limit(self, identifier: str, limit: int = 100, window: int = 3600) -> bool:
        """Rate limiting for API calls"""
        now = time.time()
        
        if identifier not in self.rate_limiter:
            self.rate_limiter[identifier] = {'count': 0, 'window_start': now}
        
        rate_data = self.rate_limiter[identifier]
        
        # Reset window if expired
        if now - rate_data['window_start'] > window:
            rate_data['count'] = 0
            rate_data['window_start'] = now
        
        # Check limit
        if rate_data['count'] >= limit:
            print(f"🚨 Rate limit exceeded for {identifier}")
            return False
        
        rate_data['count'] += 1
        return True
    
    def log_security_event(self, event_type: str, details: str):
        """Log security events"""
        timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
        log_entry = f"[{timestamp}] SECURITY {event_type}: {details}"
        
        # Write to security log
        with open('security.log', 'a') as f:
            f.write(log_entry + '\n')
        
        print(f"🔒 {log_entry}")
    
    def validate_trading_request(self, request_data: Dict) -> bool:
        """Validate trading request for security"""
        try:
            # Check required fields
            required_fields = ['symbol', 'action', 'quantity']
            for field in required_fields:
                if field not in request_data:
                    self.log_security_event('INVALID_REQUEST', f'Missing field: {field}')
                    return False
            
            # Validate symbol format
            symbol = request_data['symbol']
            if not symbol.isalnum() or len(symbol) > 20:
                self.log_security_event('INVALID_SYMBOL', f'Suspicious symbol: {symbol}')
                return False
            
            # Validate quantity
            quantity = request_data['quantity']
            if not isinstance(quantity, (int, float)) or quantity <= 0 or quantity > 10000:
                self.log_security_event('INVALID_QUANTITY', f'Suspicious quantity: {quantity}')
                return False
            
            return True
            
        except Exception as e:
            self.log_security_event('VALIDATION_ERROR', str(e))
            return False

def secure_api_call(security_instance: ProductionSecurity):
    """Decorator for securing API calls"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                # Rate limiting
                caller_id = f"{func.__name__}_{time.time()//60}"  # Per minute
                if not security_instance.rate_limit(caller_id, limit=60, window=60):
                    raise Exception("Rate limit exceeded")
                
                # Execute function
                result = func(*args, **kwargs)
                
                return result
                
            except Exception as e:
                security_instance.log_security_event('API_CALL_FAILED', f'{func.__name__}: {str(e)}')
                raise
        
        return wrapper
    return decorator

# Initialize global security instance
production_security = ProductionSecurity()

if __name__ == "__main__":
    print("🔒 Production Security Module Test")
    
    # Test encryption
    test_data = "sensitive_api_key_12345"
    encrypted = production_security.encrypt_credentials(test_data)
    decrypted = production_security.decrypt_credentials(encrypted)
    
    print(f"Original: {test_data}")
    print(f"Encrypted: {encrypted}")
    print(f"Decrypted: {decrypted}")
    print(f"Match: {test_data == decrypted}")
