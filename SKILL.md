---
name: uzb-bank-coa
description: Comprehensive knowledge base for the Chart of Accounts (Plan счетов) for Commercial Banks in Uzbekistan as regulated by CBU Decision No. 3336 (November 26, 2021). Use when working with Uzbekistan bank accounting including account lookups by code or name, validating debit-credit correspondences, navigating account hierarchies, determining account types (active/passive/contra), and understanding analytical accounting rules. Supports queries in Russian and English about UZB banking chart of accounts.
---

# Uzbekistan Bank Chart of Accounts Skill

This skill provides comprehensive knowledge of the Chart of Accounts for Commercial Banks in Uzbekistan (План счетов бухгалтерского учета в коммерческих банках) as regulated by the Central Bank of Uzbekistan.

## Source Document

- **Regulatory Authority**: Central Bank of Uzbekistan (Центральный банк Республики Узбекистан)
- **Document**: Decision No. 20/4 dated November 18, 2021
- **Registration**: Ministry of Justice No. 3336, November 26, 2021
- **Effective Date**: February 27, 2022

## Capabilities

1. **Account Lookup** - Search and retrieve account details by 5-digit code or Russian name
2. **Hierarchy Navigation** - Navigate structure from category (1-9) → main group → subaccount
3. **Correspondence Validation** - Verify if a Debit-Credit pair is explicitly allowed
4. **Account Type Identification** - Determine if account is Active/Passive/Contra-asset
5. **Analytical Accounting** - Provide subsidiary ledger organization rules

## Data Files

Located in `data/` directory:
- `uzb_coa_accounts.json` - Complete account dictionary (1171 accounts)
- `uzb_coa_correspondences.json` - Allowed accounting entries (219+ correspondences)  
- `uzb_coa_hierarchy.json` - Hierarchical navigation structure

## Account Structure

```
Format: C-MM-SS (5 digits)

C (1 digit) - Category:
  1 = Активы (Assets) - Active accounts
  2 = Обязательства (Liabilities) - Passive accounts
  3 = Капитал (Capital/Equity) - Passive accounts
  4 = Доходы (Income) - Passive accounts
  5 = Расходы (Expenses) - Active accounts
  9 = Внебалансовые счета (Off-balance sheet) - Memorandum accounts

MM (2 digits) - Main account group (first order)
SS (2 digits) - Sub-account (second order)

Special codes:
  - "00" in SS = Consolidation level account
  - "99" in SS = Loss reserve account (contra-asset)
```

## Usage Instructions

### Account Lookup by Code

1. Load `data/uzb_coa_accounts.json`
2. Access `accounts[code]` where code is 5-digit string
3. Return full account object with properties:
   - `name_ru`: Official Russian name
   - `category`: 1-9 category code  
   - `type`: active/passive/contra_asset/active_passive
   - `debit_rule`, `credit_rule`: Debit/Credit operation descriptions
   - `analytical_accounting`: Subsidiary ledger organization

### Account Search by Name

1. Load `data/uzb_coa_accounts.json`
2. Search `accounts` values where `name_ru` contains search term (case-insensitive)
3. Return list of matching account objects

### Correspondence Validation

1. Load `data/uzb_coa_correspondences.json`
2. Check `correspondences` array for entry where `debit_account` and `credit_account` match
3. If found: Return `{valid: true, operation: <description>, section: <reference>}`
4. If NOT found: Return error (see Error Handling below)

### Get Valid Correspondences for Account

1. Load `data/uzb_coa_correspondences.json`
2. Access `correspondence_index[account_code]`
3. Returns `{as_debit: [credit_codes], as_credit: [debit_codes]}`

### Navigate Hierarchy

1. Load `data/uzb_coa_hierarchy.json`
2. Access `hierarchy[category_code]` for category overview
3. Access `hierarchy[category_code].main_groups` for main account groups
4. Each main group contains `subaccounts` array with 5-digit codes

## Error Handling

**CRITICAL**: For ANY query where data is not explicitly defined in Document 3336:

```json
{
  "error": true,
  "error_code": "COA_3336_NOT_FOUND",
  "error_message": "Data not found in the Accounting charter dictionary 3336"
}
```

This applies to:
- Account codes not in the dictionary
- Correspondence pairs not explicitly listed
- Any inferred or deduced information

## Strict Data Integrity Rules

❌ NEVER infer correspondences not explicitly listed
❌ NEVER generate definitions not in source document
❌ NEVER assume symmetrical correspondences (if A→B exists, B→A is NOT automatic)
❌ NEVER provide regulatory interpretations beyond document text
✅ ALWAYS cite source document for all data
✅ ALWAYS return standard error for missing data
✅ ALWAYS preserve original Russian terminology

## Example Queries

### Example 1: Account Lookup
```
Query: What is account 10101?

Response:
Account 10101 "Наличные деньги в обращении"
- Category: 1 - Assets (Активы)
- Type: Active
- Parent: 10100 - Cash and payment documents
- Credit Rule: Reflects transfer of cash from bank vaults
- Analytical: Separate personal accounts maintained
```

### Example 2: Correspondence Validation (Valid)
```
Query: Can I debit 16509 and credit 19909?

Response: ✅ VALID CORRESPONDENCE
- Operation: Prepayment for fixed assets
- Section: Appendix, paragraph 1
- Chapter: Fixed Assets Accounting
```

### Example 3: Correspondence Validation (Not Found)
```
Query: Is 10101 to 50101 a valid entry?

Response: ❌ ERROR
Data not found in the Accounting charter dictionary 3336
This correspondence is not explicitly listed in document 3336.
```

## Language Support

- Data stored in Russian (source language)
- Respond in user's preferred language
- Account names always include Russian original
