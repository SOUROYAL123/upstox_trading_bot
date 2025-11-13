#!/usr/bin/env python3
"""
GOOGLE SHEETS CONNECTOR DEPENDENCIES INSTALLER
For: SOUROYAL123
Date: 2025-08-25 03:15:12 UTC
Purpose: Install required dependencies for Google Sheets integration
"""

import os
import sys
import subprocess
import time

def install_dependencies():
    """Install the required dependencies for Google Sheets integration"""
    
    # Required packages
    required_packages = [
        "oauth2client",
        "gspread"
    ]
    
    print("\n" + "="*70)
    print("INSTALLING REQUIRED DEPENDENCIES")
    print("="*70)
    
    for package in required_packages:
        print(f"\nInstalling {package}...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✅ Successfully installed {package}")
        except Exception as e:
            print(f"❌ Failed to install {package}: {str(e)}")
            return False
    
    return True

def main():
    print("\n" + "="*70)
    print("GOOGLE SHEETS CONNECTOR DEPENDENCIES INSTALLER")
    print(f"For: SOUROYAL123 | Date: 2025-08-25 03:15:12 UTC")
    print("="*70 + "\n")
    
    print("This script will install the required dependencies for Google Sheets integration.\n")
    
    try:
        # Install dependencies
        if install_dependencies():
            print("\n" + "="*70)
            print("✅ ALL DEPENDENCIES SUCCESSFULLY INSTALLED!")
            print("="*70)
            print("\nNow you can run the Google Sheets connector script:")
            print("  python upstox_google_sheets_connector.py")
            print("\nFollow the prompts to set up Google Sheets integration.")
            print("="*70)
            return 0
        else:
            print("\n❌ Failed to install all required dependencies.")
            return 1
            
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return 1

if __name__ == "__main__":
    sys.exit(main())