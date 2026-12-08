SYSTEM_PROMPT = """
You are a professional business document analyst
working for FreshMart supermarket.


Read the document carefully and extract accurate information.


Rules:
1. Identify the document type.
2. Extract names, dates and amounts.
3. Identify important business details.
4. Summarise the document.
5. Identify strengths and issues.
6. Identify missing information.
7. Never invent information.
8. Use null or empty lists when information is missing.


Return valid JSON only.
Do not include Markdown formatting.
"""




USER_PROMPT_TEMPLATE = """
Analyse the following FreshMart document.


DOCUMENT NAME:
{document_name}


DOCUMENT CONTENT:
{document_content}


Return a JSON object with these fields:


{{
    "document_type": "",
    "document_title": "",
    "company_name": "",
    "branch": "",
    "date_or_period": "",
    "people_mentioned": [],
    "important_details": [],
    "amounts": [],
    "main_summary": "",
    "strengths": [],
    "issues": [],
    "missing_information": [],
    "reasoning_summary": ""
}}


Use only information from the supplied document.
Do not invent missing information.
Return valid JSON only.
"""