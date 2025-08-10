from typing import List, Dict
import json
import os
import argparse

from src.prompts import data_generator_prompt
from src.agent.llm import LLMClient


class DataGenerator:
    def __init__(self):
        self.llm_client = LLMClient()

    def generate_data(self, num_samples: int = 10) -> List[Dict]:

        prompt = data_generator_prompt.format(num_samples=num_samples)
        response = self.llm_client.generate_text(query=prompt)
        print(f"Response from LLM: {response}")

        # Assuming the response is a JSON string containing the generated data
        try:
            data = eval(response)
            return data
        except Exception as e:
            print(f"Error parsing response: {e}")
            return []

    @staticmethod
    def save_data(data, file_path):
        """
        Saves the generated data to a JSON file.
        Args
            data: The data to save.
            file_path: The path to the file where data should be saved.
        """
        try:
            # if file_path is already present, skip
            if os.path.exists(file_path):
                print(f"File {file_path} already exists. Skipping save.")
                return
            with open(file_path, 'w') as f:
                json.dump(data, f, indent=4)
            print(f"Data saved to {file_path}")
        except Exception as e:
            print(f"Error saving data: {e}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Generate synthetic company profiles.")
    parser.add_argument('--num_samples', type=int, default=10, help='Number of company profiles to generate')
    parser.add_argument('--save_path', type=str, default='./data/generated_company_profiles.json', help='Output file path')

    args = parser.parse_args()
    # Initialize the data generator
    data_generator = DataGenerator()
    # Generate the data
    generated_data = data_generator.generate_data(args.num_samples)

    if generated_data:
        print(f"Generated {len(generated_data)} company profiles.")
        data_generator.save_data(generated_data, args.save_path)
    else:
        print("No data generated.")
