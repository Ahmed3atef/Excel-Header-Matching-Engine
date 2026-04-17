import pandas as pd
from main import process_excel_file

def create_excel(filename, columns, data):
    pd.DataFrame(data, columns=columns).to_excel(filename, index=False)

scenarios = [
    {
        "name": "Perfect English",
        "columns": ["employee_id", "employee_name", "department", "basic_salary"],
        "data": [[1, "John", "IT", 5000]]
    },
    {
        "name": "Perfect Arabic",
        "columns": ["رقم الموظف", "اسم الموظف", "القسم", "الراتب الأساسي"],
        "data": [[2, "Ahmed", "HR", 4000]]
    },
    {
        "name": "Mixed Aliases with extra columns",
        "columns": ["emp id", "full name", "dept", "salary", "bonus", "notes"],
        "data": [[3, "Sara", "Finance", 6000, 500, "Good"]],
    },
    {
        "name": "Fuzzy Matching (Typos)",
        "columns": ["emoployee id", "employe name", "departmnt", "basic_salry"],
        "data": [[4, "Ali", "IT", 5500]],
    },
    {
        "name": "Missing some standard fields",
        "columns": ["id", "name", "salary"], 
        "data": [[5, "Omar", 3000]],
    }
]

for i, scenario in enumerate(scenarios):
    filename = f"test_scenario_{i}.xlsx"
    create_excel(filename, scenario["columns"], scenario["data"])
    print(f"--- Scenario: {scenario['name']} ---")
    try:
        df = process_excel_file(filename)
        if df is not None:
            print(df.head())
        else:
            print("Failed to process (returned None)")
    except Exception as e:
        print(f"Exception: {e}")
    print("\n")
