#!/usr/bin/env python3
import codecs

def check_broader_context():
    try:
        with codecs.open('../nse500_live_trading_production.py', 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
        
        print("Broader context around the error:")
        print("=" * 50)
        
        for i in range(4190, min(4230, len(lines))):
            line_num = i + 1
            line_content = lines[i].rstrip()
            indent_level = len(line_content) - len(line_content.lstrip())
            marker = " <-- ERROR LINE" if line_num == 4207 else ""
            print(f"{line_num:4d}: {'  ' * (indent_level // 4)}{line_content.strip()}{marker}")
            
    except Exception as e:
        print(f"Error reading file: {e}")

if __name__ == "__main__":
    check_broader_context()
