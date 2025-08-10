import json

from .mongodb import MongoDB


def add_data_to_database(data_path: str):
    """
    Adds the generated data to the database.
    This function is a placeholder for actual database insertion logic.
    """
    # Initialize MongoDB
    mongo_db = MongoDB()

    try:
        # Load the JSON data
        with open(data_path, "r") as file:
            companies = json.load(file)

        # Insert each company
        for company in companies:
            try:
                result = mongo_db.insert_company(company)
                if result:
                    print(f"Added: {company['name']}")
                else:
                    print(f"Already exists: {company['name']}")
            except Exception as e:
                print(f"Error with {company['name']}: {e}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        mongo_db.close_connection()
        print("Done!")
