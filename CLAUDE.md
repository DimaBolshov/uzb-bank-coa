# CLAUDE.md

## Project Overview

This is a Claude AI skill providing comprehensive knowledge of the **Chart of Accounts (Plan счетов) for Commercial Banks in Uzbekistan** as regulated by the Central Bank of Uzbekistan (CBU Decision No. 3336, November 26, 2021).

## Repository Structure

```
uzb-bank-coa/
├── SKILL.md                              # Skill definition and usage instructions
├── data/
│   ├── uzb_coa_accounts.json             # Complete account dictionary (1171 accounts)
│   ├── uzb_coa_correspondences.json      # Allowed accounting entries (219+ correspondences)
│   └── uzb_coa_hierarchy.json            # Navigation structure
├── scripts/
│   ├── parse_coa_3336.py                 # Parser to regenerate data from source
│   └── validate_coa.py                   # Data validation utility
├── source/
│   └── 3336_26_11_2021_ru.md             # Original regulatory document (Russian)
└── validation_report.md                  # Data quality report
```

## Key Commands

### Regenerate Data Files
```bash
python scripts/parse_coa_3336.py
```

### Validate Data Integrity
```bash
python scripts/validate_coa.py
```

## Account Structure

Format: `C-MM-SS` (5 digits)
- `C` (1 digit) - Category: 1=Assets, 2=Liabilities, 3=Capital, 4=Income, 5=Expenses, 9=Off-balance
- `MM` (2 digits) - Main account group
- `SS` (2 digits) - Sub-account ("00" = consolidation level, "99" = reserve/contra account)

## Data Categories

| Category | Russian | English | Count |
|----------|---------|---------|-------|
| 1 | Активы | Assets | 384 |
| 2 | Обязательства | Liabilities | 237 |
| 3 | Капитал | Capital/Equity | 24 |
| 4 | Доходы | Income | 191 |
| 5 | Расходы | Expenses | 202 |
| 9 | Внебалансовые счета | Off-balance sheet | 133 |

## Critical Data Integrity Rules

- NEVER infer correspondences not explicitly listed in document 3336
- NEVER generate definitions not in source document
- NEVER assume symmetrical correspondences (A→B does NOT imply B→A)
- ALWAYS return standard error for missing data: `"Data not found in the Accounting charter dictionary 3336"`
- ALWAYS preserve original Russian terminology

## Working with the Data

### Account Lookup
Load `data/uzb_coa_accounts.json` and access `accounts[code]` where code is a 5-digit string.

### Correspondence Validation
Load `data/uzb_coa_correspondences.json` and check `correspondences` array for matching `debit_account` and `credit_account` pairs.

### Hierarchy Navigation
Load `data/uzb_coa_hierarchy.json` and navigate `hierarchy[category_code].main_groups`.

## Development Notes

- Source document is in Russian; all account names should preserve Russian original
- The parser uses regex patterns to extract account codes (Дт/Кт patterns) from markdown source
- Validation script generates `validation_report.md` with statistics and issue tracking
- No external dependencies beyond Python standard library

## Source Document Reference

- **Regulatory Authority**: Central Bank of Uzbekistan
- **Document**: Decision No. 20/4, November 18, 2021
- **Registration**: Ministry of Justice No. 3336, November 26, 2021
- **Effective Date**: February 27, 2022
