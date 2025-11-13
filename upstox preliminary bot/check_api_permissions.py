#!/usr/bin/env python3
"""
CHECK API PERMISSIONS
For: SOUROYAL123
Date: 2025-08-25 07:10:00 UTC
Purpose: Check your API token permissions
"""

import upstox_client

def check_permissions():
    access_token = input("Enter your Upstox access token: ")
    
    # Create API client
    configuration = upstox_client.Configuration()
    configuration.access_token = access_token
    api_client = upstox_client.ApiClient(configuration)
    
    # Get user profile
    user_api = upstox_client.UserApi(api_client)
    profile = user_api.get_profile(api_version='2.0')
    
    print("\nUSER PROFILE:")
    print(f"Name: {profile.data.user_name}")
    print(f"Email: {getattr(profile.data, 'email', 'Not available')}")
    
    # Try to extract permissions
    if hasattr(profile.data, 'permissions'):
        print("\nPermissions:", profile.data.permissions)
    else:
        print("\nNo explicit permissions found in profile")
    
    # Print any additional fields that might contain permission info
    print("\nAll available profile data fields:")
    for attr in dir(profile.data):
        if not attr.startswith('_'):
            try:
                value = getattr(profile.data, attr)
                if not callable(value):
                    print(f"{attr}: {value}")
            except:
                pass
    
    return True

if __name__ == "__main__":
    print("UPSTOX API PERMISSIONS CHECK")
    print("============================")
    check_permissions()