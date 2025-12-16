import os
from langchain.tools import tool
from langchain_ollama import ChatOllama
from langchain.messages import AIMessage

@tool
def get_weather(city: str) -> str:
    """Simulated tool to get weather information for a city.

    In a real implementation this would call a weather API.
    """
    return f"The current weather in {city} is sunny with a temperature of 25°C."


def sample_agent() -> None:
    """Create and use a LangChain REACT agent with Ollama LLM and a weather tool.

    This agent returns free-text responses and can call tools during reasoning.
    """
    # Build the Ollama LLM client using environment variables when available
    ollama_host = os.getenv("OLLAMA_HOST", "http://host.docker.internal:11434")
    model_name = os.getenv("OLLAMA_MODEL", "mistral")

    llm = ChatOllama(
        model=model_name,
        base_url=ollama_host,
        temperature=0.7
    ).bind_tools([get_weather])
    prompt = """You are a helpful agent that can provide information and call tools as needed.
    When you need to get the weather for a city, use the get_weather tool.
    Always provide a final answer in free text.
    """
    result = llm.invoke(
        "What's the weather like in Paris today? Also, tell me a fun fact about the city.",
    )
    if isinstance(result, AIMessage) and result.tool_calls:
        result
        print(result.tool_calls)
        print("Final Answer:", result.content)

if __name__ == "__main__":
    sample_agent()

