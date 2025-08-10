import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

from langchain_huggingface import HuggingFaceEndpoint, ChatHuggingFace
from langchain_core.prompts import PromptTemplate
from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from langchain.llms.base import LLM
from typing import Any, List, Optional

from src.prompts import system_prompt
from src.config import MODEL_NAME, HUGGINGFACE_API_TOKEN

import warnings
warnings.filterwarnings("ignore")


class LLMClient(LLM):
    """A client for interacting with a Large Language Model (LLM) using Hugging Face endpoints."""

    model_name: str = MODEL_NAME

    def __init__(self, model_name: str = None, **kwargs):
        super().__init__(**kwargs)
        if model_name:
            self.model_name = model_name

    def _call(self, query: str, stop: Optional[List[str]] = None, **kwargs: Any) -> str:
        """Required method for LangChain LLM base class."""

        model_kwargs = {
            "max_new_tokens": 512,
            "temperature": 0.0,
            "seed": 1234,
        }

        # Use the stop sequences if provided
        if stop:
            model_kwargs["stop_sequences"] = stop
            print(f"Using stop sequences: {stop}")  # Debug log

        llm = HuggingFaceEndpoint(
            repo_id=self.model_name,
            huggingfacehub_api_token=HUGGINGFACE_API_TOKEN,
            temperature=model_kwargs.get("temperature", 0.1),
            max_new_tokens=model_kwargs.get("max_new_tokens", 512),
            seed=kwargs.get("seed", 42),
            # Pass stop sequences to HuggingFace endpoint
            **{k: v for k, v in model_kwargs.items() if k in ["stop_sequences"]}
        )

        chat_model = ChatHuggingFace(llm=llm)

        prompt = ChatPromptTemplate.from_messages([
            SystemMessagePromptTemplate.from_template(system_prompt),
            HumanMessagePromptTemplate.from_template("{user_question}"),
        ])

        chain = prompt | chat_model
        response = chain.invoke({"user_question": query})

        # handle stopping sequences
        response_text = response.content

        if stop:
            for stop_seq in stop:
                if stop_seq in response_text:
                    response_text = response_text.split(stop_seq)[0]
                    print(f"Cut response at stop sequence: '{stop_seq}'")
                    break

        return response_text

    @property
    def _llm_type(self) -> str:
        """Required property for LangChain LLM base class."""
        return "huggingface_custom"

    def generate_text(self, query: str) -> str:
        """Public method for text generation."""
        return self._call(query)


class LocalLLMClient:

    def __init__(self, model_name):
        self.model_name = model_name

    def generate_text(self, query: str) -> str:
        """Generates text using the specified model."""
        tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        model = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            torch_dtype=torch.bfloat16,
            device_map="auto"
        )

        conversation = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query}
        ]
        inputs = tokenizer.apply_chat_template(
            conversation,
            add_generation_prompt=True,
            return_dict=True,
            return_tensors="pt",
        ).to(model.device)

        outputs = model.generate(
            **inputs,
            max_new_tokens=512,
            temperature=0.0,
            do_sample=False,
        )

        response = tokenizer.decode(outputs[0], skip_special_tokens=True)
        return response



if __name__ == '__main__':
    # Example usage
    model_name = "mistralai/Mistral-7B-Instruct-v0.3"  # Replace with your model name
    llm_client = LLMClient(model_name)

    prompt = "What is the capital of France?"
    generated_text = llm_client.generate_text(prompt)
    print(generated_text)
