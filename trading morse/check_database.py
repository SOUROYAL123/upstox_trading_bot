#!/usr/bin/env python3
"""
Database Schema Checker - Check the structure of the trading database
"""

import sqlite3
import os

def check_database_schema():
    """Check the database schema and content"""
    db_file = 'live_trading_bot.db'
    
    if not os.path.exists(db_file):
        print(f"❌ Database file {db_file} not found")
        return
    
    try:
        conn = sqlite3.connect(db_file)
        cursor = conn.cursor()
        
        print(f"📊 DATABASE SCHEMA: {db_file}")
        print("="*60)
        
        # Get all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        
        if not tables:
            print("❌ No tables found in database")
            return
        
        print(f"🔍 Found {len(tables)} tables:")
        for table in tables:
            table_name = table[0]
            print(f"\n📋 TABLE: {table_name}")
            
            # Get table schema
            cursor.execute(f"PRAGMA table_info({table_name});")
            columns = cursor.fetchall()
            
            if columns:
                print("   Columns:")
                for col in columns:
                    print(f"     • {col[1]} ({col[2]})")
                
                # Get row count
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                count = cursor.fetchone()[0]
                print(f"   Records: {count}")
                
                # Show sample data if exists
                if count > 0:
                    cursor.execute(f"SELECT * FROM {table_name} LIMIT 3")
                    rows = cursor.fetchall()
                    print("   Sample data:")
                    for row in rows:
                        print(f"     {row}")
            else:
                print("   No column info available")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Error checking database: {e}")

if __name__ == "__main__":
    check_database_schema()
