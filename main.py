import pandas as pd
import difflib

STANDARD_FIELDS = ["employee_id", "employee_name", "department", "basic_salary"]

ALIAS_MAP = {
    "رقم الموظف": "employee_id",
    "كود الموظف": "employee_id",
    "emp id": "employee_id",
    "id": "employee_id",
    
    "اسم الموظف": "employee_name",
    "الاسم": "employee_name",
    "name": "employee_name",
    "full name": "employee_name",
    
    "القسم": "department",
    "الإدارة": "department",
    "dept": "department",

    "الراتب الأساسي": "basic_salary",
    "المرتب": "basic_salary",
    "salary": "basic_salary"
}

def clean_data(header: str) -> str:
    """
        Clean sheet headers from spaces or symbols
    """
    if not isinstance(header, str):
        return str(header)
    return header.strip().lower()

def get_mapped_field(row_header):
    """
        Matching File Headers with knowing Headers
    """
    cleaned_header = clean_data(row_header)
    
    if cleaned_header in ALIAS_MAP:
        return ALIAS_MAP[cleaned_header]
    if cleaned_header in STANDARD_FIELDS:
        return cleaned_header
    
    closest_alias = difflib.get_close_matches(
        cleaned_header,
        ALIAS_MAP.keys(), 
        n=1,
        cutoff=0.8
    )
    
    if closest_alias:
        return ALIAS_MAP[closest_alias[0]]
    
    closest_standard = difflib.get_close_matches(
        cleaned_header,
        STANDARD_FIELDS,
        n=1,
        cutoff=0.8
    )
    if closest_standard:
        return closest_standard[0]
    
    return None

def process_excel_file(file_path: str):
    """
        Process an Excel file to extract and standardize employee data.
    """
    try:
        # Read the Excel file
        df = pd.read_excel(file_path)
        
        # Clean and map headers
        column_mapping = {}
        unmapped_columns = []
        for header in df.columns:
            mapped_field = get_mapped_field(header)
            if mapped_field:
                column_mapping[header] = mapped_field
            else:
                unmapped_columns.append(header)
                
        # Interactively prompt for missing standard fields
        for field in STANDARD_FIELDS:
            if field not in column_mapping.values():
                print(f"\n[!] The required standard field '{field}' was not recognized.")
                if unmapped_columns:
                    print(f"Available unmapped columns in your Excel: {', '.join(unmapped_columns)}")
                
                try:
                    user_input = input(f"How did you name '{field}' in your Excel? (Leave blank to skip/assign None): ").strip()
                except EOFError:
                    user_input = ""
                
                if user_input and user_input in df.columns:
                    column_mapping[user_input] = field
                    if user_input in unmapped_columns:
                        unmapped_columns.remove(user_input)
                elif user_input:
                    print(f"Warning: '{user_input}' was not found in the Excel columns either. Skipping.")
        
        # Rename columns to standardized names
        df_standardized = df.rename(columns=column_mapping)
        
        # Ensure all standard fields exist (add missing ones as empty)
        for field in STANDARD_FIELDS:
            if field not in df_standardized.columns:
                df_standardized[field] = pd.NA
        
        # Select only the standard fields
        standard_df = df_standardized[STANDARD_FIELDS]
        
        return standard_df
        
    except Exception as e:
        print(f"Error processing file {file_path}: {e}")
        return None

def main():
    file_path = "test_scenario_4.xlsx"
    standardized_df = process_excel_file(file_path)
    if standardized_df is not None:
        print("Standardized Data:")
        print(standardized_df)


if __name__ == "__main__":
    main()
