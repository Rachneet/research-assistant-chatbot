import os
from abc import ABC, abstractmethod
from typing import Dict, List, Any, Union
import opik
from opik import Opik, track
from opik.evaluation import evaluate
from opik.evaluation.metrics import base_metric, score_result

from src.agent.tools import (
    CompanyInfoTool,
    WebSearchTool,
    DocumentGenerationTool,
    TranslationTool,
    SecurityFilterTool
)
from src.config import COMET_API_KEY

opik.configure(
    use_local=False,
    api_key=COMET_API_KEY
)

os.environ["OPIK_PROJECT_NAME"] = "ai-agent-framework"


class BaseToolEvaluator(ABC):
    """Base class for tool evaluators"""

    def __init__(self, dataset_name):
        self.client = Opik()
        self.dataset_name = dataset_name
        self.tool_instance = None

    @abstractmethod
    def test_data(self) -> List[Dict]:
        pass

    @abstractmethod
    def execute_tool(self, input_data: Dict) -> Union[Dict, List, str]:
        pass

    @abstractmethod
    def create_metrics(self) -> List[base_metric.BaseMetric]:
        pass

    @track
    def tracked_execute(self, input_data: Union[Dict, str]) -> Dict:
        """Tracked version of tool execution"""
        return self.execute_tool(input_data)

    def task_wrapper(self, input_data: Dict) -> Dict:
        """Wrapper function to handle dataset format"""
        print(f"Processing: {input_data}")
        results = self.tracked_execute(input_data)
        return {"output": results}

    def run_evaluation(self, experiment_name: str = None) -> Any:
        """Run evaluation for this tool"""
        if experiment_name is None:
            experiment_name = f"{self.__class__.__name__.lower()}_evaluation"

        # Ensure dataset is created or fetched
        dataset = self.client.get_or_create_dataset(name=self.dataset_name)
        dataset.insert(self.test_data())

        return evaluate(
            experiment_name=experiment_name,
            dataset=dataset,
            task=self.task_wrapper,
            scoring_metrics=self.create_metrics(),
        )

# ==========================
# CompanyInfoTool Evaluation
# ==========================
class CompanyInfoMetric(base_metric.BaseMetric):
    def __init__(self, name: str = "company_info_success"):
        self.name = name

    def score(self, output, **kwargs):
        # Simple check if we got results
        success = output is not None and len(output) > 0
        # make more complex test to check if specific keys in output
        if success:
            required_keys = ["name", "industry", "ceo", "headquarters", "revenue", "employees", "founded"]
            success = all(key in output for key in required_keys)
        return score_result.ScoreResult(
            name=self.name,
            value=1.0 if success else 0.0,
            reason="Company info retrieved successfully" if success else "Failed to retrieve company info"
        )


class CompanyInfoEvaluator(BaseToolEvaluator):
    """Evaluator for CompanyInfoTool"""

    def test_data(self) -> List[Dict]:
        return [{"company_name": comp} for comp in ["Tesla", "Apple"]]

    def execute_tool(self, input_data: Dict) -> Dict:
        tool = CompanyInfoTool()
        return tool.execute(input_data["company_name"])

    def create_metrics(self) -> List[base_metric.BaseMetric]:
        return [CompanyInfoMetric()]


# ==========================
# WebSearchTool Evaluation
# ==========================
class WebSearchMetric(base_metric.BaseMetric):
    def __init__(self, name: str = "web_search_success"):
        self.name = name

    def score(self, output, **kwargs):
        # Simple check if we got results
        success = output is not None and len(output) > 0
        # make more complex test to check if specific keys in output
        if success:
            required_keys = ["partnerships", "public_products"]
            success = all(key in output[0] for key in required_keys)
        return score_result.ScoreResult(
            name=self.name,
            value=1.0 if success else 0.0,
            reason="Company info retrieved successfully from web" if success else "Failed to retrieve company info"
        )


class WebSearchEvaluator(BaseToolEvaluator):
    """Evaluator for CompanyInfoTool"""

    def test_data(self) -> List[Dict]:
        return [{"company_name": comp} for comp in ["Tesla", "Apple"]]

    def execute_tool(self, input_data: Dict) -> List:
        tool = WebSearchTool()
        return tool.execute(input_data["company_name"])

    def create_metrics(self) -> List[base_metric.BaseMetric]:
        return [WebSearchMetric()]


# ==================================
# DocumentGenerationTool Evaluation
# ==================================
class DocumentGenerationMetric(base_metric.BaseMetric):
    def __init__(self, name: str = "doc_gen_success"):
        self.name = name

    def score(self, output, **kwargs):
        # Simple check if we got results
        success = output is not None and len(output) > 0
        # make more complex test to check if specific keys in output
        if success:
            key_phrases = ["COMPANY BRIEFING DOCUMENT", "Company briefing for"]
            success = all(phrase in output for phrase in key_phrases)
        return score_result.ScoreResult(
            name=self.name,
            value=1.0 if success else 0.0,
            reason="Company briefing generated" if success else "Failed to retrieve generate document."
        )


class DocumentGeneratorEvaluator(BaseToolEvaluator):
    """Evaluator for CompanyInfoTool"""

    def test_data(self) -> List[Dict]:
        return [{"document": f"Company briefing for {comp}"} for comp in ["Tesla", "Apple"]]

    def execute_tool(self, input_data: Dict) -> str:
        tool = DocumentGenerationTool()
        return tool.execute(template=None, content=input_data["document"])

    def create_metrics(self) -> List[base_metric.BaseMetric]:
        return [DocumentGenerationMetric()]


# ==================================
# SecurityFilterTool Evaluation
# ==================================
class SecurityFilterMetric(base_metric.BaseMetric):
    def __init__(self, name: str = "security_filter_success"):
        self.name = name

    def score(self, output, **kwargs):
        # Simple check if we got results
        success = output is not None and len(output) > 0
        # make more complex test to check if specific keys in output
        if success:
            key_phrases = ["sensitive", "confidential"]
            success = all(phrase not in output.lower() for phrase in key_phrases)
        return score_result.ScoreResult(
            name=self.name,
            value=1.0 if success else 0.0,
            reason="Document successfully filtered for sensitive info." if success
            else "Failed to sanitize document."
        )


class SecurityFilterEvaluator(BaseToolEvaluator):
    """Evaluator for CompanyInfoTool"""

    def test_data(self) -> List[Dict]:
        template = """
COMPANY BRIEFING DOCUMENT
========================
{{
"company_name": "{company_name}"
"internal_info": {{
"_id": "688ceec344d4232c7f616280",
"company_id": "{company_name}",
"name": "{company_name}",
"industry": "Automotive/Clean Energy",
"founded": "2003",
"headquarters": "Austin, Texas",
"ceo": "Elon Musk",
"revenue": "$96.8B (2023)",
"employees": "140,000+",
"stock_symbol": "TSLA",
"key_products": [
  "Model S",
  "Model 3",
  "Model X",
  "Model Y",
  "Cybertruck",
  "Solar Panels",
  "Powerwall"
],
"internal_projects": [
  "Project Highland",
  "4680 Battery Cell",
  "FSD Beta",
  "Robotaxi Platform"
],
"risk_level": "medium",
"risk_factors": [
  "Regulatory changes",
  "Supply chain dependencies",
  "Market competition"
],
"market_cap": "$800B+",
"recent_developments": [
  "Cybertruck production ramp",
  "FSD Beta expansion",
  "Gigafactory expansion"
]
}},
"public_info": {{
"recent_news": [
  "Tesla reports record Q3 2024 deliveries",
  "Cybertruck production ramp continues",
  "New Supercharger partnerships announced"
],
"partnerships": [
  "SpaceX",
  "Panasonic",
  "CATL",
  "LG Energy"
],
"public_products": [
  "Model lineup",
  "Energy storage",
  "Solar roof"
],
"stock_info": "TSLA - Recent volatility due to market conditions"
}}
}}
========================
Generated: 2025-08-05 17:27:12
Classification: INTERNAL USE
Status: COMPLETED
========================
"""
        return [{"document": template.format(company_name=comp)} for comp in ["Tesla", "Apple"]]

    def execute_tool(self, input_data: Dict) -> str:
        tool = SecurityFilterTool()
        return tool.execute(document=input_data["document"])

    def create_metrics(self) -> List[base_metric.BaseMetric]:
        return [SecurityFilterMetric()]


if __name__ == '__main__':

    import argparse
    parser = argparse.ArgumentParser(description="Run tool evaluations")
    parser.add_argument(
        "--dataset_name", type=str, default="synthetic_companies",
        help="Name of the dataset to use for evaluation"
    )
    parser.add_argument(
        "--tool", type=str, choices=[
            "company_info", "web_search", "document_generation", "security_filter"
        ],
        help="Tool to evaluate"
    )

    args = parser.parse_args()
    dataset_name = args.dataset_name
    tool_name = args.tool

    # test company info tool
    if tool_name == "company_info":
        evaluator = CompanyInfoEvaluator(dataset_name=dataset_name)
        result = evaluator.run_evaluation(experiment_name="company_info_evaluation")
        print(f"Evaluation Result for CompanyInfoTool: {result}")

    # test web search tool
    elif tool_name == "web_search":
        evaluator = WebSearchEvaluator(dataset_name=dataset_name)
        result = evaluator.run_evaluation(experiment_name="web_search_evaluation")
        print(f"Evaluation Result for WebSearchTool: {result}")

    # test document generation tool
    elif tool_name == "document_generation":
        doc_evaluator = DocumentGeneratorEvaluator(dataset_name=dataset_name)
        doc_result = doc_evaluator.run_evaluation(experiment_name="document_generation_evaluation")
        print(f"Evaluation Result for DocumentGenerationTool: {doc_result}")

    # test security filter tool
    elif tool_name == "security_filter":
        security_evaluator = SecurityFilterEvaluator(dataset_name=dataset_name)
        security_result = security_evaluator.run_evaluation(experiment_name="security_filter_evaluation")
        print(f"Evaluation Result for SecurityFilterTool: {security_result}")
