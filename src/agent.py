#!/usr/bin/env python3
"""
LangChain Agent with Ollama Mistral Model
This script demonstrates a basic LangChain agent that connects to a local Ollama instance.
"""

import os
import sys
from typing import Optional
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

try:
    from langchain_community.llms import Ollama
    from langchain.prompts import PromptTemplate
    from langchain.chains import LLMChain
    from langchain.agents import AgentType, initialize_agent, Tool
    from langchain.memory import ConversationBufferMemory
except ImportError as e:
    logger.error(f"Failed to import required libraries: {e}")
    logger.error("Make sure all dependencies are installed from requirements.txt")
    sys.exit(1)


class OllamaAgent:
    """A LangChain agent using Ollama Mistral model."""
    
    def __init__(
        self,
        model_name: str = "mistral",
        base_url: Optional[str] = None,
        temperature: float = 0.7
    ):
        """
        Initialize the Ollama agent.
        
        Args:
            model_name: Name of the Ollama model to use
            base_url: Ollama server URL (defaults to OLLAMA_HOST env var or localhost)
            temperature: Model temperature for response generation
        """
        self.model_name = model_name
        self.base_url = base_url or os.getenv("OLLAMA_HOST", "http://host.docker.internal:11434")
        self.temperature = temperature
        
        logger.info(f"Initializing Ollama agent with model: {model_name}")
        logger.info(f"Connecting to Ollama at: {self.base_url}")
        
        try:
            # Initialize the Ollama LLM
            self.llm = Ollama(
                model=self.model_name,
                base_url=self.base_url,
                temperature=self.temperature
            )
            
            # Test connection
            logger.info("Testing connection to Ollama...")
            response = self.llm.invoke("Hello")
            logger.info(f"Connection successful! Response: {response[:100]}...")
            
        except Exception as e:
            logger.error(f"Failed to initialize Ollama LLM: {e}")
            logger.error("Make sure Ollama is running on your Windows host")
            logger.error(f"Expected URL: {self.base_url}")
            raise
    
    def simple_query(self, question: str) -> str:
        """
        Execute a simple query without agents.
        
        Args:
            question: The question to ask
            
        Returns:
            The model's response
        """
        logger.info(f"Processing query: {question}")
        try:
            response = self.llm.invoke(question)
            return response
        except Exception as e:
            logger.error(f"Query failed: {e}")
            raise
    
    def chain_query(self, question: str, context: Optional[str] = None) -> str:
        """
        Execute a query using LangChain with a prompt template.
        
        Args:
            question: The question to ask
            context: Optional context for the question
            
        Returns:
            The model's response
        """
        template = """You are a helpful AI assistant. 
        
        {context}
        
        Question: {question}
        
        Answer: Let me help you with that."""
        
        prompt = PromptTemplate(
            template=template,
            input_variables=["context", "question"]
        )
        
        chain = LLMChain(llm=self.llm, prompt=prompt)
        
        try:
            response = chain.invoke({
                "context": context or "Use your general knowledge to answer.",
                "question": question
            })
            return response["text"]
        except Exception as e:
            logger.error(f"Chain query failed: {e}")
            raise
    
    def interactive_mode(self):
        """Run the agent in interactive mode."""
        logger.info("Starting interactive mode. Type 'exit' or 'quit' to stop.")
        print("\n" + "="*60)
        print("LangChain Agent with Ollama Mistral")
        print("="*60)
        print("Type your questions below. Type 'exit' or 'quit' to stop.\n")
        
        while True:
            try:
                question = input("\nYou: ").strip()
                
                if question.lower() in ['exit', 'quit', 'q']:
                    print("Goodbye!")
                    break
                
                if not question:
                    continue
                
                print("\nAgent: ", end="", flush=True)
                response = self.simple_query(question)
                print(response)
                
            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except Exception as e:
                print(f"\nError: {e}")
                logger.error(f"Interactive mode error: {e}")


def run_tests(agent: OllamaAgent):
    """Run some basic tests to verify the agent is working."""
    logger.info("Running basic tests...")
    
    tests = [
        "What is Python?",
        "Explain what Docker is in one sentence.",
        "Write a simple function in Python to add two numbers."
    ]
    
    print("\n" + "="*60)
    print("Running Test Queries")
    print("="*60)
    
    for i, test in enumerate(tests, 1):
        print(f"\n[Test {i}] Question: {test}")
        print("-" * 60)
        try:
            response = agent.simple_query(test)
            print(f"Response: {response}")
        except Exception as e:
            print(f"Test failed: {e}")
            return False
    
    print("\n" + "="*60)
    print("All tests passed!")
    print("="*60 + "\n")
    return True


def main():
    """Main entry point."""
    # Get configuration from environment
    model_name = os.getenv("OLLAMA_MODEL", "mistral")
    ollama_host = os.getenv("OLLAMA_HOST", "http://host.docker.internal:11434")
    
    logger.info(f"Starting LangChain Agent")
    logger.info(f"Model: {model_name}")
    logger.info(f"Ollama Host: {ollama_host}")
    
    try:
        # Initialize the agent
        agent = OllamaAgent(
            model_name=model_name,
            base_url=ollama_host,
            temperature=0.7
        )
        
        # Check command line arguments
        if len(sys.argv) > 1:
            if sys.argv[1] == "test":
                # Run tests
                run_tests(agent)
            else:
                # Treat arguments as a query
                query = " ".join(sys.argv[1:])
                response = agent.simple_query(query)
                print(f"\nResponse:\n{response}\n")
        else:
            # Run in interactive mode
            agent.interactive_mode()
            
    except Exception as e:
        logger.error(f"Agent failed to start: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
