# UZB Bank Chart of Accounts Skill

A Claude AI skill providing comprehensive knowledge of the **Chart of Accounts for Commercial Banks in Uzbekistan** (План счетов бухгалтерского учета в коммерческих банках) as regulated by the Central Bank of Uzbekistan.

## 📋 Source Document

- **Regulatory Authority**: Central Bank of Uzbekistan (Центральный банк Республики Узбекистан)
- **Document**: Decision No. 20/4 dated November 18, 2021
- **Registration**: Ministry of Justice No. 3336, November 26, 2021
- **Effective Date**: February 27, 2022

## 📊 Data Coverage

| Category | Name (RU) | Name (EN) | Accounts |
|----------|-----------|-----------|----------|
| 1 | Активы | Assets | 384 |
| 2 | Обязательства | Liabilities | 237 |
| 3 | Капитал | Capital/Equity | 24 |
| 4 | Доходы | Income | 191 |
| 5 | Расходы | Expenses | 202 |
| 9 | Внебалансовые счета | Off-balance sheet | 133 |

**Total: 1,171 accounts and 219 correspondence entries**

## 🚀 Features

- **Account Lookup** - Search by 5-digit code or Russian name
- **Hierarchy Navigation** - Browse from category → main group → subaccount
- **Correspondence Validation** - Verify if Debit-Credit pairs are allowed per regulations
- **Account Type Identification** - Determine Active/Passive/Contra-asset status
- **Analytical Accounting Rules** - Subsidiary ledger organization guidance

## 📁 Structure

```
uzb-bank-coa/
├── SKILL.md                              # Skill definition and usage instructions
├── data/
│   ├── uzb_coa_accounts.json             # Complete account dictionary
│   ├── uzb_coa_correspondences.json      # Allowed accounting entries
│   └── uzb_coa_hierarchy.json            # Navigation structure
├── scripts/
│   ├── parse_coa_3336.py                 # Parser to regenerate data from source
│   └── validate_coa.py                   # Data validation utility
├── source/
│   └── 3336_26_11_2021_ru.md             # Original regulatory document
└── validation_report.md                  # Data quality report
```

## 💻 Installation

### For Claude.ai Users

1. Download the `uzb-bank-coa.skill` file from [Releases](../../releases)
2. Upload it to Claude via Settings → Skills

### For Developers

Clone this repository and use the data files directly:

```bash
git clone https://github.com/YOUR_USERNAME/uzb-bank-coa.git
```

## 📖 Usage Examples

### Account Lookup
```
Q: What is account 10101?

A: Account 10101 "Наличные деньги в обращении" (Cash in circulation)
   - Category: 1 - Assets
   - Type: Active
   - Parent: 10100
```

### Correspondence Validation
```
Q: Can I debit 16509 and credit 19909?

A: ✅ VALID - Prepayment for fixed assets acquisition
   Reference: Appendix, paragraph 1
```

### Search by Name
```
Q: Find accounts containing "кредит"

A: Returns all loan-related accounts...
```

## ⚠️ Important Notes

- Data is sourced **exclusively** from CBU Document 3336
- Correspondences are validated only if **explicitly listed** in the document
- The skill does NOT infer or deduce unlisted correspondences
- For missing data, returns: "Data not found in the Accounting charter dictionary 3336"

## 🔄 Regenerating Data

To regenerate the JSON data files from the source document:

```bash
python scripts/parse_coa_3336.py
python scripts/validate_coa.py
```

## 📄 License

MIT License - See [LICENSE](LICENSE) file

## 🤝 Contributing

Contributions are welcome! Please ensure any changes maintain accuracy with the official CBU document.

## 📬 Contact

For questions about this skill or Uzbekistan banking regulations, please open an issue.

---

*This skill is not officially affiliated with the Central Bank of Uzbekistan. Data is provided for informational purposes only.*
