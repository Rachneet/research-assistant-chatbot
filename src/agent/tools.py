import os
import logging
import re
from datetime import datetime
from abc import ABC, abstractmethod
from typing import Union
from langchain_community.utilities import SerpAPIWrapper

from src.database.mongodb import MongoDB
from src.config import USE_MONGO

from dotenv import load_dotenv
load_dotenv()


logger = logging.getLogger(__name__)


class AgentTool(ABC):

    """
    Abstract base class for tools used by agents.
    """

    @abstractmethod
    def execute(self, **kwargs):
        pass

    @abstractmethod
    def get_description(self):
        pass


class CompanyInfoTool(AgentTool):
    """
    Tool for retrieving information about a company.
    """

    def __init__(self, connection_string: str = None):

        try:
            self.db = MongoDB(connection_string)
            self.is_connected: bool = True
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            self.is_connected: bool = False
            # If connection fails, we can still use dummy data for testing

        # insert dummy company data
        self.company_data = {
            "tesla":
            {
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
            }
        }

    def execute(self, company_name: str) -> dict:
        """
        Executes the tool to retrieve company information.

        Args:
            company_name (str): The name of the company to retrieve information for.

        Returns:
            dict: A dictionary containing company information.
        """
        logger.info(f"Retrieving information for company: {company_name}")
        company_name = company_name.strip()

        if self.is_connected and USE_MONGO:
            return self.db.find_company(company_name)
        else:
            logger.warning("Using mock data due to failed database connection.")
            company_key = company_name.lower().strip()

            if company_key in self.company_data:
                return self.company_data[company_key]

    def get_description(self):
        return "Retrieves information about a specified company."

    def close(self):
        """
        Closes the database connection if it exists.
        """
        if self.is_connected:
            self.db.close_connection()
            logger.info("Database connection closed.")
        else:
            logger.warning("No active database connection to close.")


class WebSearchTool(AgentTool):

    def __init__(self):
        self.serp_api_key = os.getenv("SERP_API_KEY", "")

    def execute(self, company_name: str) -> list:

        try:
            if self.serp_api_key:
                search = SerpAPIWrapper(serpapi_api_key=self.serp_api_key)
                query = f"Public products and partnerships of {company_name}"
                results = search.run(query)

            else:
                # mock search results if SERP_API_KEY is not set
                mock_results = {
                    "tesla": {
                        "recent_news": [
                            "Tesla reports record Q3 2024 deliveries",
                            "Cybertruck production ramp continues",
                            "New Supercharger partnerships announced"
                        ],
                        "partnerships": ["SpaceX", "Panasonic", "CATL", "LG Energy"],
                        "public_products": ["Model lineup", "Energy storage", "Solar roof"],
                        "stock_info": "TSLA - Recent volatility due to market conditions"
                    },
                    "apple": {
                        "recent_news": [
                            "iPhone 15 Pro sales exceed expectations",
                            "Vision Pro mixed reality headset development",
                            "AI integration across product lineup"
                        ],
                        "partnerships": ["Samsung", "TSMC", "Foxconn", "OpenAI"],
                        "public_products": ["Consumer electronics", "Services", "Wearables"],
                        "stock_info": "AAPL - Strong performance in services segment"
                    }
                }

                company_key = company_name.lower().strip()
                # mock to get the company name from the text search if available in our mock data
                mock_companies = mock_results.keys()
                key = [k for k in mock_companies if company_key in k or k in company_key]

                results = [mock_results.get(key[0], {"error": "No mock data available for this company."})]

            return results

        except Exception as e:
            logger.error(f"Error during web search: {e}")
            return [{"error": str(e)}]

    def get_description(self):
        return "Performs a web search for the specified query and returns results."


class TranslationTool(AgentTool):
    """
    Tool for translating documents.
    """

    def execute(self, document: str, target_language: str) -> str:
        """
        Translates a document into a specified language.

        Args:
            document (str): The document to be translated.
            target_language (str): The language to translate the document into.

        Returns:
            str: The translated document.
        """

        # This is a placeholder for actual translation logic.
        # In a real implementation, you would integrate with a translation API or library.
        logger.info(f"Translating document to {target_language}")

        # Mock translation for demonstration purposes
        translated_document = document

        return translated_document

    def get_description(self):
        return "Translates a document into a specified language."


class DocumentGenerationTool(AgentTool):
    """
    Tool for generating documents based on templates and content dictionaries.
    """
    def execute(self, template: Union[str, None], content: str) -> str:
        """
        Generates a document based on a template and content dictionary.

        Args:
            template (str): The template to use for document generation.
            content (str): A string containing content to fill the template.

        Returns:
            str: The generated document.
        """
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            logger.info("Generating document from template")

            base_template = """
COMPANY BRIEFING DOCUMENT
========================
{content}
========================
Generated: {current_time}
Classification: INTERNAL USE
Status: COMPLETED
"""

            if template is None:
                template = base_template

            generated_document = template.format(
                content=content,
                current_time=current_time
            )
            logger.info("Document generated successfully")

        except Exception as e:
            logger.error(f"Error in generating document: {e}")
            generated_document = template.format(
                content_dict="Error generating document: " + str(e),
                current_time=current_time
            )

        return generated_document

    def get_description(self):
        return "Generates a document based on a template and content dictionary."


class SecurityFilterTool(AgentTool):
    """
    Tool for filtering documents based on security policies.
    """

    def execute(self, document: str) -> str:
        """
        Filters a document based on security policies.

        Args:
            document (str): The document to be filtered.

        Returns:
            str: The filtered document.
        """
        logger.info("Applying security filter to document")

        sensitive_keys = ["internal_projects", "confidential_info", "sensitive_data", "classification"]

        filtered_document = document

        for key in sensitive_keys:
            # Match JSON-style key with a value (string, object, array)
            # e.g., "internal_projects": [...] or "classification": "INTERNAL USE"
            pattern = re.compile(
                rf'"{re.escape(key)}"\s*:\s*(\[.*?\]|\{{.*?\}}|".*?")',
                re.IGNORECASE | re.DOTALL
            )

            def redact_match(match):
                logger.warning(f"Redacting key: {key}")
                return f'"{key}": [REDACTED]'

            filtered_document = pattern.sub(redact_match, filtered_document)

        logger.info("Security filter applied successfully")
        return filtered_document

    def get_description(self):
        return "Filters a document based on security policies."
