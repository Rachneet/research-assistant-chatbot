import logging
from pymongo import MongoClient

from src.config import MONGO_USER, MONGO_PASS, MONGO_HOST, MONGO_PORT

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MongoDB:
    def __init__(self, uri: str = None, db_name: str = "research_assistant"):

        self.connection_string = uri or f"mongodb://{MONGO_USER}:{MONGO_PASS}@{MONGO_HOST}:{MONGO_PORT}/"
        self.db_name = db_name
        self.collection_name = "companies"

        self.client = None
        self.db = None
        self.collection = None

        self._connect()
        self._initialize_data()

    def _connect(self):
        """
        Establishes a connection to the MongoDB database.

        Returns:
        """
        try:
            self.client = MongoClient(self.connection_string)
            self.db = self.client[self.db_name]
            self.collection = self.db[self.collection_name]

            logging.info(f"Connected to MongoDB at {self.connection_string}, database: "
                         f"{self.db_name}, collection: {self.collection_name}")

        except Exception as e:
            print(f"Error connecting to MongoDB: {e}")
            raise

    def _initialize_data(self):
        """
        Initializes the MongoDB collection with predefined company data.
        """

        companies = [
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
            },

            {
                "company_id": "apple_inc",
                "name": "Apple",
                "industry": "Technology/Consumer Electronics",
                "founded": "1976",
                "headquarters": "Cupertino, California",
                "ceo": "Tim Cook",
                "revenue": "$394.3B (2023)",
                "employees": "161,000+",
                "stock_symbol": "AAPL",
                "key_products": ["iPhone", "iPad", "Mac", "Apple Watch", "AirPods", "Apple TV", "HomePod"],
                "internal_projects": ["Project Titan", "Apple Glass", "M-series chips", "Apple Car"],
                "risk_level": "low",
                "risk_factors": ["China market dependency", "Supply chain risks", "Regulatory scrutiny"],
                "market_cap": "$3T+",
                "recent_developments": [
                    "Vision Pro launch",
                    "M3 chip announcement",
                    "AI integration across products"
                ],
            },
        ]

        try:
            for company in companies:
                self.insert_company(company_data=company)
        except Exception as e:
            logging.error(f"Error initializing data: {e}")
            raise

    def insert_company(self, company_data: dict):
        """
        Inserts a company document into the MongoDB collection.

        Args:
            company_data (dict): The company data to insert.

        Returns:
            The inserted document ID.
        """

        # company_data must be a dictionary
        if not isinstance(company_data, dict):
            logging.error("company_data must be a dictionary.")
            raise ValueError("company_data must be a dictionary.")

        # check if company already in database
        if self.collection.find_one({"name": company_data.get("name")}):
            logging.info(f"Company {company_data['name']} already exists in the database.")
            return None

        try:
            result = self.collection.insert_one(company_data)
            logging.info(f"Inserted company: {company_data['name']} with ID: {result.inserted_id}")
            return result.inserted_id
        except Exception as e:
            logging.error(f"Error inserting company: {e}")
            raise

    def find_company(self, company_name: str):
        """
        Finds a company document in the MongoDB collection by name.

        Args:
            company_name (str): The name of the company to find.

        Returns:
            The company document if found, otherwise None.
        """
        try:
            company = self.collection.find_one({"name": company_name})
            if company:
                logging.info(f"Found company: {company_name}")
            else:
                logging.info(f"Company {company_name} not found.")
            return company
        except Exception as e:
            logging.error(f"Error finding company: {e}")
            raise

    def close_connection(self):
        if self.client:
            self.client.close()
            logger.info("MongoDB connection closed.")
