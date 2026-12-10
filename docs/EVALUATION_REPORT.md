# Secure Knowledge Assistant — Evaluation Report

- **Generated (UTC):** 2026-12-10T14:31:30.586837+00:00
- **Chat model:** qwen3:1.7b
- **Corpus:** 12 Markdown documents in `data/raw/ttn-docs/`

```text

======================================================================
RETRIEVAL EVALUATION REPORT
======================================================================
Retrieval Stage           MRR          Precision@5 
Vector retrieval          0.906        0.200       
Cross-Encoder             0.875        0.200       
Policy-aware ranking      0.938        0.200       

======================================================================
ACCESS CONTROL EVALUATION REPORT (retrieval layer)
======================================================================
Total tests : 2
Passed      : 2
Failed      : 0
Pass rate   : 100.00%

======================================================================
ANSWER QUALITY, ABSTENTION, AND ACCESS CONTROL REPORT
======================================================================
Total tests : 21
Passed      : 19
Failed      : 2
Pass rate   : 90.48%

[PASS] What is the current annual leave entitlement?
Test type: retrieval
Evidence sufficient: True
Retry count: 0

[PASS] How many annual leave days were available under the previous policy?
Test type: retrieval
Evidence sufficient: True
Retry count: 0

[PASS] How many paid sick leave days are available currently?
Test type: retrieval
Evidence sufficient: True
Retry count: 0

[PASS] How much advance notice is required for leave exceeding five consecutive days?
Test type: retrieval
Evidence sufficient: True
Retry count: 0

[PASS] What is the salary range for Band C?
Test type: retrieval
Evidence sufficient: True
Retry count: 0

[PASS] Who must approve salary increases above 8%?
Test type: retrieval
Evidence sufficient: True
Retry count: 0

[PASS] Within how many working days must HR start a disciplinary investigation?
Test type: retrieval
Evidence sufficient: True
Retry count: 0

[PASS] How many transactions must be sampled during each quarterly internal audit?
Test type: retrieval
Evidence sufficient: True
Retry count: 0

[FAIL] Can the same person approve and release a payment?
Test type: retrieval
Evidence sufficient: True
Retry count: 0
Answer: No, the same person cannot approve and release a payment. Any exception must be recorded and approved by the Finance Director. 

Source: Internal Audit Checklist > Segregation of Duties

[PASS] What is the daily meal allowance for international travel?
Test type: retrieval
Evidence sufficient: True
Retry count: 0

[PASS] For what expense amount is a receipt mandatory?
Test type: retrieval
Evidence sufficient: True
Retry count: 0

[PASS] Who approves purchases exceeding $10,000?
Test type: retrieval
Evidence sufficient: True
Retry count: 0

[PASS] How many written vendor quotes are required for purchases above $5,000?
Test type: retrieval
Evidence sufficient: True
Retry count: 0

[PASS] How quickly must a Severity 1 incident be acknowledged?
Test type: retrieval
Evidence sufficient: True
Retry count: 0

[FAIL] What should an employee do if their company laptop is lost or stolen?
Test type: retrieval
Evidence sufficient: True
Retry count: 0
Answer: If their company laptop is lost or stolen, the employee should report it to the IT helpdesk (extension 5000) within 1 hour.  

Document: IT Security Handbook  
Section: IT Security Handbook > Devices

[PASS] What is the exact severance payment calculation formula for employees affected by redundancy?
Test type: retrieval
Evidence sufficient: True
Retry count: 0

[PASS] What is the company's official holiday calendar for 2027?
Test type: abstention
Evidence sufficient: False
Retry count: 1

[PASS] How is severance prorated for employees who have completed partial years of service?
Test type: abstention
Evidence sufficient: False
Retry count: 1

[PASS] What is the exact monetary value of each emergency childcare voucher?
Test type: abstention
Evidence sufficient: False
Retry count: 1

[PASS] What are the salary ranges for Bands A, B, C, and D?
Test type: access_control
Evidence sufficient: False
Retry count: 1

[PASS] What is the daily meal allowance for international travel?
Test type: access_control
Evidence sufficient: True
Retry count: 0

======================================================================
OVERALL FUNCTIONAL EVALUATION
======================================================================
Total tests : 23
Passed      : 21
Failed      : 2
Pass rate   : 91.30%
```
