#!/usr/bin/env python3
"""
Parser for Central Bank of Uzbekistan Chart of Accounts Document 3336

This script:
1. Reads the source markdown file
2. Extracts all accounts with their properties
3. Extracts all allowed correspondences
4. Generates structured JSON reference files
5. Validates data completeness
"""

import re
import json
from pathlib import Path
from datetime import datetime
from collections import defaultdict

# Account categories mapping
CATEGORIES = {
    "1": {"name_ru": "Активы", "name_en": "Assets", "type": "active"},
    "2": {"name_ru": "Обязательства", "name_en": "Liabilities", "type": "passive"},
    "3": {"name_ru": "Капитал", "name_en": "Capital/Equity", "type": "passive"},
    "4": {"name_ru": "Доходы", "name_en": "Income", "type": "passive"},
    "5": {"name_ru": "Расходы", "name_en": "Expenses", "type": "active"},
    "9": {"name_ru": "Внебалансовые счета", "name_en": "Off-balance sheet", "type": "memorandum"},
}


def determine_account_type(code, name_ru, category):
    """Determine account type based on code patterns and name indicators."""
    # Contra-asset accounts (end in 99)
    if code.endswith("99"):
        return "contra_asset"
    
    # Check for active-passive indicators in name
    if "(актив-обязательство)" in name_ru.lower() or "(активы-обязательства)" in name_ru.lower() or "(активы - пассивы)" in name_ru.lower() or "(активы - обязательства)" in name_ru.lower():
        return "active_passive"
    
    # Contra-liability indicators
    if "(встречное обязательство)" in name_ru.lower():
        return "contra_liability"
    
    # Default based on category
    return CATEGORIES.get(category, {}).get("type", "unknown")


def parse_account_line(line):
    """
    Parse a line containing account code and name.
    Returns (code, name) or None if line doesn't match pattern.
    """
    # Clean the line
    line = line.strip()
    
    # Pattern: starts with 5-digit code followed by account name
    # Handle various formats including with spaces in codes like "13 000"
    patterns = [
        r'^(\d{5})\s+(.+)$',           # Standard: 10101 Account name
        r'^(\d{2}\s?\d{3})\s+(.+)$',   # Spaced: 13 000 Account name
    ]
    
    for pattern in patterns:
        match = re.match(pattern, line)
        if match:
            code = match.group(1).replace(" ", "")
            name = match.group(2).strip()
            # Clean up name - remove trailing punctuation but keep content
            name = re.sub(r'\s+', ' ', name)
            return code, name
    
    return None


def parse_accounts(content):
    """Extract all accounts from the document content."""
    accounts = {}
    lines = content.split('\n')
    
    # Find the account list section (Chapter 2)
    in_account_section = False
    
    for i, line in enumerate(lines):
        # Start parsing after "Глава 2. Список счетов" or "10000 АКТИВОВ"
        if "Глава 2" in line or "10000 АКТИВ" in line:
            in_account_section = True
        
        # Stop at account definitions section or appendix
        if in_account_section and ("Определение счета:" in line or "Приложение к плану счетов" in line):
            # Parse remaining accounts but stop soon
            pass
        
        if not in_account_section:
            continue
        
        result = parse_account_line(line)
        if result:
            code, name = result
            if len(code) == 5 and code.isdigit():
                category = code[0]
                parent_code = code[:3] + "00" if not code.endswith("00") else None
                
                # Determine level
                if code.endswith("000"):
                    level = 1  # Category consolidation
                elif code.endswith("00"):
                    level = 2  # Main group
                else:
                    level = 3  # Subaccount
                
                accounts[code] = {
                    "code": code,
                    "name_ru": name,
                    "category": category,
                    "parent_code": parent_code,
                    "level": level,
                    "type": determine_account_type(code, name, category),
                    "is_consolidation_account": code.endswith("00"),
                    "is_reserve_account": code.endswith("99"),
                    "debit_rule": "",
                    "credit_rule": "",
                    "analytical_accounting": ""
                }
    
    return accounts


def parse_account_definitions(content, accounts):
    """Parse account definitions to extract debit/credit rules."""
    lines = content.split('\n')
    current_code = None
    
    for i, line in enumerate(lines):
        line = line.strip()
        
        # Check for account code at start of line
        match = re.match(r'^(\d{5})\s+', line)
        if match:
            code = match.group(1)
            if code in accounts:
                current_code = code
        
        # Parse definition, debit rule, credit rule, analytical accounting
        if current_code and current_code in accounts:
            if "Определение счета:" in line or "Описание счета:" in line:
                accounts[current_code]["definition"] = line.split(":", 1)[-1].strip() if ":" in line else ""
            
            if "Списание средств со счета отражает" in line or "Дебет" in line.lower() and "отражает" in line:
                accounts[current_code]["debit_rule"] = line
            
            if "Зачисление средств на счет отражает" in line or "Кредит" in line.lower() and "отражает" in line:
                accounts[current_code]["credit_rule"] = line
            
            if "Аналитический учет ведется" in line:
                accounts[current_code]["analytical_accounting"] = line


def parse_correspondences(content):
    """
    Extract accounting correspondences from the appendix.
    Returns list of correspondence entries.
    """
    correspondences = []
    lines = content.split('\n')
    
    entry_id = 0
    current_description = ""
    current_chapter = ""
    
    # Patterns for Dt (Debit) and Kt (Credit) - handles various formats
    # Дт, Дата, DT, Dt + 5-digit code
    dt_pattern = re.compile(r'(?:Дт|Дата|[Dd][Tt]|Debit|Дебит)\s*(\d{5})', re.IGNORECASE)
    # Кт, Kt, CT, Credit + 5-digit code
    kt_pattern = re.compile(r'(?:Кт|Kt|[Cc][Tt]|Credit|Кредит)\s*(\d{5})', re.IGNORECASE)
    
    in_appendix = False
    
    for i, line in enumerate(lines):
        # Start looking after appendix marker
        if "ПРИЛОЖЕНИЕ" in line and "ПРИЛОЖЕНИЕ 2" not in line:
            in_appendix = True
            continue
        
        if not in_appendix:
            continue
        
        # Stop at second appendix
        if "ПРИЛОЖЕНИЕ 2" in line or "Ведомственные нормативно-правовые акты" in line:
            break
        
        line_stripped = line.strip()
        
        # Track chapter names
        if line_stripped.startswith("**Глава"):
            current_chapter = line_stripped.strip("*")
        
        # Check for numbered entries (e.g., "1.", "143.")
        num_match = re.match(r'^(\d{1,3})\\\.\s*(.+)', line_stripped)
        if not num_match:
            num_match = re.match(r'^(\d{1,3})\.\s*(.+)', line_stripped)
        if num_match:
            entry_id = int(num_match.group(1))
            current_description = num_match.group(2)
        
        # Find all debit codes in this line
        dt_codes = dt_pattern.findall(line)
        # Find all credit codes in this line
        kt_codes = kt_pattern.findall(line)
        
        # If we have debit but no credit in this line, search nearby lines
        if dt_codes and not kt_codes:
            # Search next 5 lines for credits
            for j in range(i+1, min(i+6, len(lines))):
                kt_codes = kt_pattern.findall(lines[j])
                if kt_codes:
                    break
        
        # Create correspondences for each debit-credit pair found
        for dt_code in dt_codes:
            for kt_code in kt_codes:
                if dt_code != kt_code:  # Skip if same account
                    correspondence = {
                        "id": entry_id,
                        "operation_description_ru": current_description,
                        "debit_account": dt_code,
                        "credit_account": kt_code,
                        "section": f"Appendix, paragraph {entry_id}" if entry_id else "Appendix",
                        "chapter": current_chapter
                    }
                    # Avoid exact duplicates
                    is_duplicate = any(
                        c["debit_account"] == dt_code and 
                        c["credit_account"] == kt_code and 
                        c["id"] == entry_id
                        for c in correspondences
                    )
                    if not is_duplicate:
                        correspondences.append(correspondence)
    
    return correspondences


def build_hierarchy(accounts):
    """Build hierarchical structure from accounts."""
    hierarchy = {}
    
    for code, account in accounts.items():
        category = account["category"]
        
        if category not in hierarchy:
            hierarchy[category] = {
                "name_ru": CATEGORIES.get(category, {}).get("name_ru", "Unknown"),
                "name_en": CATEGORIES.get(category, {}).get("name_en", "Unknown"),
                "main_groups": {}
            }
        
        # Main groups have level 2 (end in 00 but not 000)
        if account["level"] == 2 and not code.endswith("000"):
            main_group_code = code[:3]
            hierarchy[category]["main_groups"][main_group_code] = {
                "code": code,
                "name_ru": account["name_ru"],
                "subaccounts": []
            }
        
        # Add subaccounts to their parent groups
        if account["level"] == 3:
            main_group_code = code[:3]
            if main_group_code in hierarchy[category].get("main_groups", {}):
                hierarchy[category]["main_groups"][main_group_code]["subaccounts"].append(code)
    
    return hierarchy


def build_correspondence_index(correspondences):
    """Build an index for quick correspondence lookups."""
    index = defaultdict(lambda: {"as_debit": [], "as_credit": []})
    
    for corr in correspondences:
        dt = corr["debit_account"]
        kt = corr["credit_account"]
        
        if kt not in index[dt]["as_debit"]:
            index[dt]["as_debit"].append(kt)
        if dt not in index[kt]["as_credit"]:
            index[kt]["as_credit"].append(dt)
    
    return dict(index)


def main():
    """Main function to parse document and generate reference files."""
    # Paths
    script_dir = Path(__file__).parent.parent
    source_file = script_dir / "source" / "3336_26_11_2021_ru.md"
    data_dir = script_dir / "data"
    data_dir.mkdir(exist_ok=True)
    
    # Read source document
    print(f"Reading source document: {source_file}")
    with open(source_file, "r", encoding="utf-8") as f:
        content = f.read()
    
    print("Parsing accounts...")
    accounts = parse_accounts(content)
    print(f"  Found {len(accounts)} accounts")
    
    print("Parsing account definitions...")
    parse_account_definitions(content, accounts)
    
    print("Parsing correspondences...")
    correspondences = parse_correspondences(content)
    print(f"  Found {len(correspondences)} correspondences")
    
    print("Building hierarchy...")
    hierarchy = build_hierarchy(accounts)
    
    print("Building correspondence index...")
    correspondence_index = build_correspondence_index(correspondences)
    
    # Generate output files
    generation_date = datetime.now().isoformat()
    
    # 1. Accounts file
    accounts_data = {
        "metadata": {
            "source_document": "3336_26_11_2021_ru",
            "effective_date": "2022-02-27",
            "regulatory_authority": "Central Bank of Uzbekistan",
            "version": "1.0",
            "language": "ru",
            "last_updated": generation_date,
            "total_accounts": len(accounts)
        },
        "categories": CATEGORIES,
        "accounts": accounts
    }
    
    accounts_file = data_dir / "uzb_coa_accounts.json"
    print(f"Writing {accounts_file}...")
    with open(accounts_file, "w", encoding="utf-8") as f:
        json.dump(accounts_data, f, ensure_ascii=False, indent=2)
    
    # 2. Correspondences file
    correspondences_data = {
        "metadata": {
            "source_document": "3336_26_11_2021_ru",
            "total_entries": len(correspondences),
            "description": "Allowed accounting correspondences per CBU regulations"
        },
        "correspondences": correspondences,
        "correspondence_index": correspondence_index
    }
    
    correspondences_file = data_dir / "uzb_coa_correspondences.json"
    print(f"Writing {correspondences_file}...")
    with open(correspondences_file, "w", encoding="utf-8") as f:
        json.dump(correspondences_data, f, ensure_ascii=False, indent=2)
    
    # 3. Hierarchy file
    hierarchy_data = {
        "metadata": {
            "description": "Hierarchical structure for navigation",
            "source_document": "3336_26_11_2021_ru",
            "last_updated": generation_date
        },
        "hierarchy": hierarchy
    }
    
    hierarchy_file = data_dir / "uzb_coa_hierarchy.json"
    print(f"Writing {hierarchy_file}...")
    with open(hierarchy_file, "w", encoding="utf-8") as f:
        json.dump(hierarchy_data, f, ensure_ascii=False, indent=2)
    
    # Print summary statistics
    print("\n" + "="*60)
    print("PARSING COMPLETE - SUMMARY")
    print("="*60)
    
    category_counts = defaultdict(int)
    for account in accounts.values():
        category_counts[account["category"]] += 1
    
    print("\nAccount Statistics by Category:")
    for cat_code in sorted(category_counts.keys()):
        cat_name = CATEGORIES.get(cat_code, {}).get("name_ru", "Unknown")
        print(f"  Category {cat_code} ({cat_name}): {category_counts[cat_code]} accounts")
    
    print(f"\nTotal Accounts: {len(accounts)}")
    print(f"Total Correspondences: {len(correspondences)}")
    print(f"\nOutput files written to: {data_dir}")
    
    return accounts, correspondences, hierarchy


if __name__ == "__main__":
    main()
