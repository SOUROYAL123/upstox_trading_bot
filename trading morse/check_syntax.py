#!/usr/bin/env python3
import codecs

def check_syntax_error():
    try:
        with codecs.open('../nse500_live_trading_production.py', 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
        
        print(f"Total lines in file: {len(lines)}")
        print("\nLines around 4207:")
        
        for i in range(4200, min(4215, len(lines))):
            line_num = i + 1
            line_content = lines[i].rstrip()
            marker = " <-- ERROR LINE" if line_num == 4207 else ""
            print(f"{line_num:4d}: {repr(line_content)}{marker}")
            
    except Exception as e:
        print(f"Error reading file: {e}")

if __name__ == "__main__":
    check_syntax_error()
