أهلاً بك! مشكلة اختلاف أسماء الأعمدة (Headers) من ملف إكسيل للتاني أو من موظف لموظف هي تحدي كلاسيكي جداً في هندسة البيانات (Data Engineering)، وتقدر تبني نظام قوي جداً يتعامل معاها بفاعلية داخل **Frappe & ERPNext v15** وبدون استخدام أي ذكاء اصطناعي (No AI).
عشان تعمل ده بشكل برمجي منطقي (Deterministic Logic)، إنت محتاج تبني **"محرك مطابقة" (Matching Engine)** بيعتمد على 3 طبقات أساسية.
إليك الخطوات المعمارية والبرمجية لبناء هذا النظام:
### 1. تنظيف البيانات الأساسي (Data Sanitization)
أغلب الاختلافات بتكون في المسافات، الحروف الكبيرة والصغيرة، أو الرموز. أول خطوة هي توحيد شكل الـ Header قبل أي مقارنة.
 * تحويل كل الحروف لـ Lowercase (لو إنجليزي).
 * إزالة المسافات الزائدة من البداية والنهاية (Strip).
 * إزالة الرموز الخاصة زي _ أو - واستبدالها بمسافة.
### 2. قاموس المرادفات (Alias Mapping Dictionary)
دي الطريقة الأقوى والأسرع. هتعمل Dictionary (JSON أو Python Dict) بيحتوي على أسماء الحقول الأساسية في ERPNext، وكل المرادفات المحتملة ليها اللي الموظفين بيكتبوها.
### 3. خوارزمية المطابقة التقريبية (Fuzzy String Matching)
لو الـ Header مش موجود في القاموس، هنستخدم خوارزمية بتحسب نسبة التشابه بين الكلمة اللي الموظف كاتبها وبين الكلمات اللي في القاموس (زي خوارزمية Levenshtein Distance). في بايثون، ده موجود جاهز في مكتبة difflib.
### التطبيق العملي بالكود في Frappe (Python Backend)
تقدر تعمل White-list function في ملف api.py أو server_script تقرأ ملف الإكسيل وتطبق اللوجيك ده:
```python
import frappe
import difflib
import pandas as pd # يمكنك استخدام frappe.utils.xlsxutils لقراءة الملف أيضاً

# 1. الحقول القياسية في الدوك تايب بتاعك في ERPNext
STANDARD_FIELDS = ["employee_id", "employee_name", "department", "basic_salary"]

# 2. قاموس المرادفات (Mapping Table)
ALIAS_MAP = {
    # Employee ID variations
    "رقم الموظف": "employee_id",
    "كود الموظف": "employee_id",
    "emp id": "employee_id",
    "id": "employee_id",
    
    # Employee Name variations
    "اسم الموظف": "employee_name",
    "الاسم": "employee_name",
    "name": "employee_name",
    "full name": "employee_name",
    
    # Department variations
    "القسم": "department",
    "الإدارة": "department",
    "dept": "department",
    
    # Salary variations
    "الراتب الأساسي": "basic_salary",
    "المرتب": "basic_salary",
    "salary": "basic_salary"
}

def clean_header(header):
    """تنظيف الـ Header من المسافات الزائدة وتوحيد حالته"""
    if not isinstance(header, str):
        return str(header)
    return header.strip().lower()

def get_mapped_field(raw_header):
    """دالة لمحاولة التعرف على الـ Header"""
    cleaned_header = clean_header(raw_header)
    
    # 1. هل هو مطابق تماماً لمرادف في القاموس؟
    if cleaned_header in ALIAS_MAP:
        return ALIAS_MAP[cleaned_header]
        
    # 2. هل هو مطابق تماماً لحقل أساسي؟
    if cleaned_header in STANDARD_FIELDS:
        return cleaned_header
        
    # 3. المطابقة التقريبية (Fuzzy Matching) في حالة وجود أخطاء إملائية بسيطة
    # cutoff=0.8 تعني أننا نريد نسبة تطابق 80% على الأقل
    closest_alias = difflib.get_close_matches(cleaned_header, ALIAS_MAP.keys(), n=1, cutoff=0.8)
    if closest_alias:
        return ALIAS_MAP[closest_alias[0]]
        
    closest_standard = difflib.get_close_matches(cleaned_header, STANDARD_FIELDS, n=1, cutoff=0.8)
    if closest_standard:
        return closest_standard[0]
        
    # فشل التعرف على الحقل
    return None

@frappe.whitelist()
def process_excel_upload(file_url):
    # قراءة الملف (بافتراض استخدام pandas للتسهيل)
    # في Frappe يفضل جلب مسار الملف من الـ File DocType
    file_doc = frappe.get_doc("File", {"file_url": file_url})
    file_path = file_doc.get_full_path()
    
    df = pd.read_excel(file_path)
    
    mapped_data = []
    unmapped_headers = set()
    
    # بناء خريطة الأعمدة لهذا الملف تحديداً
    column_mapping = {}
    for col in df.columns:
        mapped_field = get_mapped_field(col)
        if mapped_field:
            column_mapping[col] = mapped_field
        else:
            unmapped_headers.add(col)
            
    # لو في أعمدة النظام معرفش يقراها، ممكن نرجعها للـ Frontend عشان اليوزر يختارها يدوي
    if unmapped_headers:
        return {
            "status": "requires_manual_mapping",
            "unmapped_headers": list(unmapped_headers),
            "suggested_mapping": column_mapping
        }
        
    # لو كل الأعمدة اتعرفت، نقدر نملى الداتا في الـ ERPNext
    for index, row in df.iterrows():
        doc_data = {}
        for original_col, standard_field in column_mapping.items():
            doc_data[standard_field] = row[original_col]
            
        # إنشاء الدوكيومنت
        try:
            new_doc = frappe.get_doc({
                "doctype": "Your Custom DocType",
                **doc_data
            })
            new_doc.insert()
        except Exception as e:
            frappe.log_error(message=str(e), title="Excel Import Error")
            
    return {"status": "success", "message": "تم إدخال البيانات بنجاح"}

```
### كيف تجعل هذا النظام "فعالاً جداً"؟
 1. **التعلم التراكمي (بدون AI):**
   عندما يفشل النظام في التعرف على Header معين (ويتم إرجاعه للـ Frontend ليقوم المستخدم بربطه يدوياً بـ Dropdown list)، قم ببرمجة النظام ليأخذ هذا الربط اليدوي ويحفظه في قاعدة البيانات داخل الـ ALIAS_MAP (كـ DocType مخصص للمرادفات). هكذا، في المرة القادمة التي يرفع فيها الموظف نفس الملف بالاسم الغريب، سيتعرف عليه النظام تلقائياً. هكذا يكون النظام Smart ولكن بـ Rule-based logic وليس AI.
 2. **الـ Data Validation:**
   الـ Headers مش كفاية، تأكد إن الداتا اللي تحت الـ Header نوعها صحيح. مثلاً، إذا كان الحقل "راتب" basic_salary، تأكد قبل عمل new_doc.insert() أن القيمة الموجودة يمكن تحويلها لـ float، وإلا أرسل رسالة خطأ واضحة للمستخدم.