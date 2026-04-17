import unittest
import pandas as pd
import os
from unittest.mock import patch
from main import process_excel_file, STANDARD_FIELDS

class TestMatchingExcelHeaders(unittest.TestCase):
    def setUp(self):
        self.patcher = patch("builtins.input", return_value="")
        self.patcher.start()
        self.scenarios = [
            {
                "name": "perfect_english",
                "columns": ["employee_id", "employee_name", "department", "basic_salary"],
                "data": [[1, "John Doe", "IT", 5000]]
            },
            {
                "name": "perfect_arabic",
                "columns": ["رقم الموظف", "اسم الموظف", "القسم", "الراتب الأساسي"],
                "data": [[2, "Ahmed Ali", "HR", 4000]]
            },
            {
                "name": "mixed_aliases_with_extra_columns",
                "columns": ["emp id", "full name", "dept", "salary", "bonus", "notes"],
                "data": [[3, "Sara Smith", "Finance", 6000, 500, "Excellent performance"]],
            },
            {
                "name": "fuzzy_matching_typos",
                "columns": ["emoployee id", "employe name", "departmnt", "basic_salry"],
                "data": [[4, "Ali Omar", "IT", 5500]],
            },
            {
                "name": "missing_some_standard_fields",
                "columns": ["id", "name", "salary"], 
                "data": [[5, "Omar Zaki", 3000]],
            },
            {
                "name": "real_world_messy_headers",
                "columns": ["  Employee ID  ", "Full Name ", "Department", "Salary "],
                "data": [[6, "Mona", "Sales", 4500]],
            }
        ]
        
        # Create Excel files for each scenario
        for s in self.scenarios:
            filename = f"{s['name']}.xlsx"
            df = pd.DataFrame(s['data'], columns=s['columns'])
            df.to_excel(filename, index=False)

    def tearDown(self):
        self.patcher.stop()
        # Clean up created Excel files
        for s in self.scenarios:
            filename = f"{s['name']}.xlsx"
            if os.path.exists(filename):
                os.remove(filename)

    def test_perfect_english(self):
        df = process_excel_file("perfect_english.xlsx")
        self.assertIsNotNone(df)
        self.assertListEqual(list(df.columns), STANDARD_FIELDS)

    def test_perfect_arabic(self):
        df = process_excel_file("perfect_arabic.xlsx")
        self.assertIsNotNone(df)
        self.assertListEqual(list(df.columns), STANDARD_FIELDS)

    def test_mixed_aliases_with_extra_columns(self):
        df = process_excel_file("mixed_aliases_with_extra_columns.xlsx")
        self.assertIsNotNone(df)
        self.assertListEqual(list(df.columns), STANDARD_FIELDS)
        # Verify extra columns are dropped
        self.assertNotIn("bonus", df.columns)

    def test_fuzzy_matching_typos(self):
        df = process_excel_file("fuzzy_matching_typos.xlsx")
        self.assertIsNotNone(df)
        self.assertListEqual(list(df.columns), STANDARD_FIELDS)

    def test_missing_some_standard_fields(self):
        df = process_excel_file("missing_some_standard_fields.xlsx")
        self.assertIsNotNone(df, "Should return a dataframe even if some columns are missing")
        self.assertListEqual(list(df.columns), STANDARD_FIELDS)
        # Check if the missing column "department" exists but has NaN/None
        self.assertTrue(pd.isna(df["department"].iloc[0]))

    def test_real_world_messy_headers(self):
        df = process_excel_file("real_world_messy_headers.xlsx")
        self.assertIsNotNone(df)
        self.assertListEqual(list(df.columns), STANDARD_FIELDS)

if __name__ == "__main__":
    unittest.main()
