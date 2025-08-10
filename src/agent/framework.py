import logging
import json
import re
import argparse
from datetime import datetime
from typing import Any

from langchain_core.prompts import PromptTemplate
from langchain.agents import AgentExecutor, create_react_agent
from langchain.agents import AgentOutputParser
from langchain.schema import AgentAction, AgentFinish
from langchain_core.tools import tool

from src.agent.tools import CompanyInfoTool, WebSearchTool, TranslationTool, DocumentGenerationTool, SecurityFilterTool
from src.prompts import react_agent_prompt
from src.agent.llm import LLMClient

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# suppress warnings from langchain
import warnings
warnings.filterwarnings("ignore")


@tool
def get_company_info(company_name: str) -> str:
    """
    Get the company information from the internal database using the company_name.
    """
    tool = CompanyInfoTool()

    # Ensure the company name is cleaned and normalized
    # Convert to string and strip whitespace
    cleaned_name = str(company_name).strip()

    # Remove extra whitespace and quotes
    cleaned_name = re.sub(r'\s+', ' ', cleaned_name).strip()
    cleaned_name = cleaned_name.strip('"\'')

    # Capitalize first letter of each word for consistency
    cleaned_name = ' '.join(word.capitalize() for word in cleaned_name.split())

    try:
        logger.info(f"Fetching company info for: {cleaned_name}")
        result = tool.execute(cleaned_name)
        if isinstance(result, dict) and '_id' in result:
            result['_id'] = str(result['_id'])
        if result:
            return json.dumps(result, indent=2)
        else:
            return f"DATABASE RESULT: No information found for {cleaned_name} in internal database."
    except Exception as e:
        logging.error(f"Error retrieving company information: {e}")
        return json.dumps({"error": str(e)})


@tool
def web_search(company_name: str) -> str:
    """
    Perform a web search for the given company name.
    """
    tool = WebSearchTool()

    try:
        logger.info(f"Searching for company: {company_name}")
        result = tool.execute(company_name)
        return json.dumps(result, indent=2)
    except Exception as e:
        logging.error(f"Error performing web search: {e}")
        return json.dumps({"error": str(e)})

@tool
def translate_document(document: str, target_language: str = "German") -> str:
    """
    Translate the company briefing document into the specified language.
    """
    tool = TranslationTool()

    try:
        logger.info(f"Translating document to {target_language}")
        translated_document = tool.execute(document, target_language)
        # Return the translated string directly for easier use by the agent
        return translated_document
    except Exception as e:
        logging.error(f"Error translating document: {e}")
        # Return a structured error message
        return f"Error: {str(e)}"

@tool
def generate_document(content: str) -> str:
    """
    Generate a structured briefing document based on the input content.
    The generated document should be in the Markdown format for easy readability.
    """
    tool = DocumentGenerationTool()

    try:
        logger.info("Generating document")
        # Create a simple, clean document format
        document = tool.execute(
            template=None,
            content=content
        )

        logger.info("Document generated successfully")
        return document
    except Exception as e:
        logging.error(f"Error in document generation: {e}")


@tool
def security_filter(document: str) -> str:
    """
    Apply security filters to the company document to ensure no sensitive data leaks.
    """
    tool = SecurityFilterTool()

    try:
        logger.info("Applying security filter to document")
        filtered_document = tool.execute(document)
        return json.dumps(filtered_document)
    except Exception as e:
        logging.error(f"Error applying security filter: {e}")
        return json.dumps({"error": str(e)})


class OutputParser(AgentOutputParser):
    def parse(self, text: str):
        """More robust parsing with better error handling"""

        print(f"Parsing: {text[:200]}...")

        text = text.strip()

        # Case 1: Clear Final Answer
        if "Final Answer:" in text:
            final_match = re.search(r"Final Answer:\s*(.*)", text, re.DOTALL)
            if final_match:
                final = final_match.group(1).strip()
                print("Final Answer found")
                return AgentFinish(return_values={"output": final}, log=text)

        # Case 2: Standard Action/Action Input format
        action_pattern = r"Action:\s*([^\n]+)"
        input_pattern = r"Action Input:\s*([^\n]+(?:\n(?!Action:|Thought:|Observation:|Final Answer:).*)*)"

        action_match = re.search(action_pattern, text)
        input_match = re.search(input_pattern, text, re.DOTALL)

        if action_match and input_match:
            action = action_match.group(1).strip()
            action_input = input_match.group(1).strip()

            # Clean up quotes and extra formatting
            if action_input.startswith('"') and action_input.endswith('"'):
                action_input = action_input[1:-1]

            print(f"Action: {action}, Input: {action_input[:50]}...")
            return AgentAction(tool=action, tool_input=action_input, log=text)

        # Case 3: Handle malformed JSON in Action Input
        if "Action:" in text and "Action Input:" in text:
            try:
                action_match = re.search(r"Action:\s*([^\n]+)", text)
                if action_match:
                    action = action_match.group(1).strip()

                    # Extract everything after "Action Input:" until next section
                    input_section = text.split("Action Input:")[-1]
                    input_section = input_section.split("Observation:")[0]
                    input_section = input_section.split("Thought:")[0]
                    input_section = input_section.split("Action:")[0]

                    action_input = input_section.strip()

                    print(f"Recovered Action: {action}")
                    return AgentAction(tool=action, tool_input=action_input, log=text)
            except:
                pass

        # Case 4: If agent seems done but no clear format
        completion_keywords = ['briefing', 'document', 'generated', 'completed', 'summary']
        if any(keyword in text.lower() for keyword in completion_keywords) and len(text) > 100:
            print(f"Treating as completion")
            return AgentFinish(return_values={"output": text}, log=text)

        # Case 5: Last resort - return as final answer if substantial content
        if len(text.strip()) > 50:
            print(f"Defaulting to final answer")
            return AgentFinish(return_values={"output": text}, log=text)

        # Case 6: Can't parse
        print(f"Parse failed")
        raise ValueError(f"Could not parse LLM output: `{text}`")


class ResearchAssistantAgent:
    def __init__(self):
        # Initialize tools
        self.tools = [
            # final_answer,
            get_company_info,
            web_search,
            translate_document,
            generate_document,
            security_filter
        ]

        self.llm = LLMClient()

        # Create the agent with the tools and prompt
        self.agent = self._create_agent()
        self.agent_executor = AgentExecutor(
            agent=self.agent,
            tools=self.tools,
            verbose=True,
            max_iterations=7,
            handle_parsing_errors=True,
            return_intermediate_steps=True,
        )

    def _create_agent(self):
        """
        Creates an agent with the necessary tools.
        """

        prompt = PromptTemplate(
            template=react_agent_prompt,
            input_variables=["input", "agent_scratchpad"],
            partial_variables={
                "tools": "\n".join([f"{tool.name}: {tool.description}" for tool in self.tools]),
                "tool_names": ", ".join([tool.name for tool in self.tools])
            },
        )

        return create_react_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=prompt,
            output_parser=OutputParser(),
        )

    def execute_task(self, instruction: str) -> dict[str, Any]:
        """
        Execute research task using LangChain agent
        """
        logger.info(f"Executing LangChain task: {instruction}")

        start_time = datetime.now()

        try:
            # Execute the agent
            result = self.agent_executor.invoke({"input": instruction})

            execution_time = (datetime.now() - start_time).total_seconds()

            return {
                "success": True,
                "result": {
                    "output": result.get("output", "No output generated"),
                    "intermediate_steps": result.get("intermediate_steps", [])
                },
                "metadata": {
                    "execution_time": execution_time,
                    "steps_taken": len(result.get("intermediate_steps", [])),
                    "tools_available": [tool.name for tool in self.tools]
                }
            }

        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"LangChain agent execution failed: {str(e)}")

            return {
                "success": False,
                "error": str(e),
                "metadata": {
                    "execution_time": execution_time,
                    "failure_point": "agent_execution"
                }
            }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Run the Research Assistant Agent")
    parser.add_argument('--instruction', type=str, required=True, help='Instruction for the agent to execute')
    args = parser.parse_args()

    # Initialize the agent
    agent = ResearchAssistantAgent()

    # Example usage of the agent
    # args.instruction = "Generate a company briefing for Tesla."
    result = agent.execute_task(args.instruction)
    print("Execution Result:", result)

    # test the tools
    # print(generate_document.args_schema.model_json_schema())
    # print(translate_document.args_schema.model_json_schema())
    # print(get_company_info.args_schema.model_json_schema())
    # print(web_search.args_schema.model_json_schema())
    # print(security_filter.args_schema.model_json_schema())
