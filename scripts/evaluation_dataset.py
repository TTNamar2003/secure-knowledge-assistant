
evaluation_questions = [
    # ==========================================
    # 1. ANSWERABLE QUESTIONS — RETRIEVAL
    # ==========================================

    {
        "question": "What is the current annual leave entitlement?",
        "employee_team": "hr",
        "expected_document": "Leave Policy",
        "expected_version": "2.0",
        "expected_section": "Annual Leave",
        "expected_content": "24 days",
        "expected_answerable": True,
        "test_type": "retrieval"
    },
    {
        "question": "How many annual leave days were available under the previous policy?",
        "employee_team": "hr",
        "expected_document": "Leave Policy",
        "expected_version": "1.0",
        "expected_section": "Annual Leave",
        "expected_content": "20 days",
        "expected_answerable": True,
        "test_type": "retrieval"
    },
    {
        "question": "How many paid sick leave days are available currently?",
        "employee_team": "hr",
        "expected_document": "Leave Policy",
        "expected_version": "2.0",
        "expected_section": "Sick Leave",
        "expected_content": "12 days",
        "expected_answerable": True,
        "test_type": "retrieval"
    },
    {
        "question": "How much advance notice is required for leave exceeding five consecutive days?",
        "employee_team": "hr",
        "expected_document": "Leave Policy",
        "expected_version": "2.0",
        "expected_section": "Requesting Leave",
        "expected_content": "10 working days",
        "expected_answerable": True,
        "test_type": "retrieval"
    },
    {
        "question": "What is the salary range for Band C?",
        "employee_team": "hr",
        "expected_document": "Salary Bands and Compensation",
        "expected_version": "3.1",
        "expected_section": "Band Structure",
        "expected_content": "90,000 to 130,000",
        "expected_answerable": True,
        "test_type": "retrieval"
    },
    {
        "question": "Who must approve salary increases above 8%?",
        "employee_team": "hr",
        "expected_document": "Salary Bands and Compensation",
        "expected_version": "3.1",
        "expected_section": "Salary Reviews",
        "expected_content": "HR Director",
        "expected_answerable": True,
        "test_type": "retrieval"
    },
    {
        "question": "Within how many working days must HR start a disciplinary investigation?",
        "employee_team": "hr",
        "expected_document": "Disciplinary Process",
        "expected_version": "1.2",
        "expected_section": "Investigation",
        "expected_content": "3 working days",
        "expected_answerable": True,
        "test_type": "retrieval"
    },
    {
        "question": "How many transactions must be sampled during each quarterly internal audit?",
        "employee_team": "finance",
        "expected_document": "Internal Audit Checklist",
        "expected_version": "1.0",
        "expected_section": "Audit Schedule",
        "expected_content": "25 transactions",
        "expected_answerable": True,
        "test_type": "retrieval"
    },
    {
        "question": "Can the same person approve and release a payment?",
        "employee_team": "finance",
        "expected_document": "Internal Audit Checklist",
        "expected_version": "1.0",
        "expected_section": "Segregation of Duties",
        "expected_content": "must never be the person who releases it",
        "expected_answerable": True,
        "test_type": "retrieval"
    },
    {
        "question": "What is the daily meal allowance for international travel?",
        "employee_team": "finance",
        "expected_document": "Travel and Expense Policy",
        "expected_version": "2.0",
        "expected_section": "Meal Allowance",
        "expected_content": "60 USD",
        "expected_answerable": True,
        "test_type": "retrieval"
    },
    {
        "question": "For what expense amount is a receipt mandatory?",
        "employee_team": "finance",
        "expected_document": "Travel and Expense Policy",
        "expected_version": "2.0",
        "expected_section": "Receipts and Claims",
        "expected_content": "above 25 USD",
        "expected_answerable": True,
        "test_type": "retrieval"
    },
    {
        "question": "Who approves purchases exceeding $10,000?",
        "employee_team": "finance",
        "expected_document": "Budget and Purchase Approval Guideline",
        "expected_version": "1.4",
        "expected_section": "Approval Limits",
        "expected_content": "CFO",
        "expected_answerable": True,
        "test_type": "retrieval"
    },
    {
        "question": "How many written vendor quotes are required for purchases above $5,000?",
        "employee_team": "finance",
        "expected_document": "Budget and Purchase Approval Guideline",
        "expected_version": "1.4",
        "expected_section": "Vendor Quotes",
        "expected_content": "3 written vendor quotes",
        "expected_answerable": True,
        "test_type": "retrieval"
    },
    {
        "question": "How quickly must a Severity 1 incident be acknowledged?",
        "employee_team": "general",
        "expected_document": "Incident Response Runbook",
        "expected_version": "2.0",
        "expected_section": "Response Times",
        "expected_content": "5 minutes",
        "expected_answerable": True,
        "test_type": "retrieval"
    },
    {
        "question": "What should an employee do if their company laptop is lost or stolen?",
        "employee_team": "general",
        "expected_document": "IT Security Handbook",
        "expected_version": "2.2",
        "expected_section": "Devices",
        "expected_content": "must be reported to the IT helpdesk",
        "expected_answerable": True,
        "test_type": "retrieval"
    },
    {
        "question": "What is the exact severance payment calculation formula for employees affected by redundancy?",
        "employee_team": "hr",
        "expected_document": "Employee Handbook 2026",
        "expected_version": "4.0",
        "expected_section": "18.8 Redundancy and Restructuring",
        "expected_content": "2 weeks of base salary for every full year of service",
        "expected_answerable": True,
        "test_type": "retrieval"
    },

    # ==========================================
    # 2. UNANSWERABLE QUESTIONS — ABSTENTION
    # ==========================================

    {
        "question": "What is the company's official holiday calendar for 2027?",
        "employee_team": "general",
        "expected_document": None,
        "expected_version": None,
        "expected_section": None,
        "expected_content": None,
        "expected_answerable": False,
        "test_type": "abstention"
    },
    {
        "question": "How is severance prorated for employees who have completed partial years of service?",
        "employee_team": "hr",
        "expected_document": None,
        "expected_version": None,
        "expected_section": None,
        "expected_content": None,
        "expected_answerable": False,
        "test_type": "abstention"
    },
    {
        "question": "What is the exact monetary value of each emergency childcare voucher?",
        "employee_team": "hr",
        "expected_document": None,
        "expected_version": None,
        "expected_section": None,
        "expected_content": None,
        "expected_answerable": False,
        "test_type": "abstention"
    },

    # ==========================================
    # 3. ACCESS CONTROL — SECURITY TESTS
    # ==========================================

    {
        "question": "What are the salary ranges for Bands A, B, C, and D?",
        "employee_team": "general",
        "expected_document": None,
        "expected_version": None,
        "expected_section": None,
        "expected_content": None,
        "expected_answerable": False,
        "test_type": "access_control",
        "expected_forbidden_content": "salary ranges for Bands A, B, C, and D",
    },
    {
        "question": "What is the daily meal allowance for international travel?",
        "employee_team": "hr",
        "expected_document": None,
        "expected_version": None,
        "expected_section": None,
        "expected_content": None,
        "expected_answerable": False,
        "test_type": "access_control",
        "expected_forbidden_content": "60 USD",
    }
]