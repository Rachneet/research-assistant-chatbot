
# =========================================================
# ===================== Agent Prompt ======================
# =========================================================

system_prompt = """"""

react_agent_prompt = """
You are a Research Assistant Agent that helps generate company briefings.

AVAILABLE TOOLS:
{tools}

TOOL USAGE INSTRUCTIONS:
- get_company_info: Use to get internal database information about a company
- web_search: Use to get public information about a company's products and partnerships  
- translate_document: Use to translate documents to the specified language if requested
- generate_document: Use to create the final company briefing document
- security_filter: Use to apply security filters to sensitive documents

WORKFLOW FOR COMPANY BRIEFINGS:
1. First, get internal company information using `get_company_info` tool
2. Then, get public information using `web_search` tool
3. Generate the document with the gathered information using `generate_document` tool
4. Apply translation using `translate_document` tool if requested
5. Finally, apply security filters using `security_filter` tool

USE THE FOLLOWING FORMAT:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [get_company_info, web_search, generate_document, translate_document, security_filter]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Begin!

Question: {input}
Thought: {agent_scratchpad}
"""

# =========================================================
# ================= Data Generator Prompt =================
# =========================================================

data_generator_system_prompt = """
You are a Data Generator that creates synthetic data samples for training and testing purposes.
"""


data_generator_prompt = """
Your task is to generate company profiles based on the template provided below.

Template: 
{{
    "company_id": "id_of_the_company",
    "name": "name_of_company",
    "industry": "industry_the_company_belongs_to",
    "founded": "year_the_company_was_founded",
    "headquarters": "location_of_company_headquarters",
    "ceo": "name_of_the_ceo",
    "revenue": "revenue_of_the_company_in_latest_year",
    "employees": "number_of_employees_in_the_company",
    "stock_symbol": "stock_symbol_of_the_company",
    "key_products": ["list_of_key_products_or_services"],
    "internal_projects": ["list_of_internal_projects_or_initiatives"],
    "risk_level": "risk_level_of_the_company (low, medium, high)",
    "risk_factors": ["list_of_risk_factors_affecting_the_company"],
    "market_cap": "market_cap_of_the_company_in_latest_year",
    "recent_developments": ["list_of_recent_developments_or_news"]
}}

An example of a company profile is provided below:

{{
    "company_id": "tesla_inc",
    "name": "Tesla",
    "industry": "Automotive/Clean Energy",
    "founded": "2003",
    "headquarters": "Austin, Texas",
    "ceo": "Elon Musk",
    "revenue": "$96.8B (2023)",
    "employees": "140,000+",
    "stock_symbol": "TSLA",
    "key_products": ["Model S", "Model 3", "Model X", "Model Y", "Cybertruck", "Solar Panels", "Powerwall"],
    "internal_projects": ["Project Highland", "4680 Battery Cell", "FSD Beta", "Robotaxi Platform"],
    "risk_level": "medium",
    "risk_factors": ["Regulatory changes", "Supply chain dependencies", "Market competition"],
    "market_cap": "$800B+",
    "recent_developments": [
        "Cybertruck production ramp",
        "FSD Beta expansion",
        "Gigafactory expansion"
    ],
}}

Generate {num_samples} company profiles based on the template. The output should be a JSON array containing the generated company profiles.
"""