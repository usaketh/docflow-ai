POLICIES={
'healthcare': {'required':['claim','insurance card'], 'fields':['patient_id','claim_amount'], 'policy':'Require claim and insurance card. Verify patient identifiers and route conflicting values to human review.'},
'finance': {'required':['application','pay stub'], 'fields':['applicant_id','monthly_income'], 'policy':'Require application and pay stub. Verify applicant identifiers and income consistency. Never make credit decisions automatically.'},
'accounting': {'required':['invoice','purchase order'], 'fields':['vendor_id','amount'], 'policy':'Require invoice and purchase order. Verify vendor identifiers and matching amounts before payment review.'},
'hr': {'required':['onboarding form','identity record'], 'fields':['employee_id','start_date'], 'policy':'Require onboarding form and identity record. Verify employee identifiers and start dates. Human approval is required.'}}
