# Excel Header Matching Engine

A robust Python utility designed to standardize employee data from Excel files by automatically mapping inconsistent column headers to a set of predefined system fields. This is a common solution for processing data from multiple sources where naming conventions vary (e.g., "Full Name" vs "اسم الموظف").

## The Problem

When importing data from multiple users or departments, Excel files often have different names for the same column. One person might use "ID", another "Code", and another "رقم الموظف". Manually renaming these columns is tedious and error-prone. This script automates that process using a multi-layered matching logic.

## Features

- **Multi-Layered Matching Logic**:
    1. **Data Sanitization**: Automatically cleans headers (lowercasing, trimming spaces).
    2. **Alias Mapping**: Uses a configurable dictionary to translate known synonyms (e.g., "Dept" → "department").
    3. **Fuzzy String Matching**: Employs `difflib` to intelligently detect headers with typos or minor variations (e.g., "Employee Name" → "employee_name") with an 80% similarity threshold.
- **Interactive Correction**: If a required field cannot be identified automatically, the script prompts the user to manually select the correct column from the Excel file.
- **Bi-lingual Support**: Built-in support for common Arabic and English HR terminology.
- **Standardized Output**: Produces a clean pandas DataFrame containing only the required fields, with missing fields filled as `NA`.

## Standard Fields

The script targets the following standard fields:
- `employee_id`
- `employee_name`
- `department`
- `basic_salary`

## Getting Started

### Prerequisites

- **Python 3.14**
- [uv](https://github.com/astral-sh/uv) (recommended for high-performance dependency management)

### Installation

Clone the repository and install dependencies using `uv`:

```bash
uv sync
```

### Usage

1. Configure your target file path in `main.py` or ensure your Excel file is available.
2. Run the script:

```bash
uv run python main.py
```

3. If any required fields are missing, follow the terminal prompts to map them manually.

## How It Works

The matching engine follows a deterministic logic to ensure accuracy:

1. **Clean**: Input headers are stripped and lowercased.
2. **Exact Match/Alias**: Checks if the cleaned header exists in the `ALIAS_MAP`.
3. **Fuzzy Match (Aliases)**: Compares the header against all known aliases using the Levenshtein-like distance.
4. **Fuzzy Match (Standard)**: Compares the header against the standard field names themselves.
5. **Interactive Fallback**: If everything fails, it lists all unmapped columns and asks the user: *"How did you name [field] in your Excel?"*

## Example

| Input Excel Headers | Standardized Field |
| :--- | :--- |
| `كود الموظف` | `employee_id` |
| `Full Name` | `employee_name` |
| `Dept.` | `department` |
| `الراتب الأساسي` | `basic_salary` |

---
*Derived from the "Matching Engine" architecture for Frappe & ERPNext.*
