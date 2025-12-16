# LangChain Agent with Ollama

A Docker-based LangChain agent that connects to a local Ollama Mistral model running on your Windows host machine.

## Prerequisites

1. **Docker Desktop for Windows** installed and running
2. **Ollama** installed on your Windows host
3. **Mistral model** pulled in Ollama

### Install Ollama and Mistral

```powershell
# Install Ollama (if not already installed)
# Download from: https://ollama.ai/download

# Pull the Mistral model
ollama pull mistral

# Verify Ollama is running (should return version info)
ollama --version

# Test Mistral model
ollama run mistral "Hello, how are you?"
```

## Project Structure

```
.
├── Dockerfile              # Docker image definition
├── docker-compose.yaml     # Docker Compose configuration
├── requirements.txt        # Python dependencies
├── agent.py               # Main agent script
├── README.md              # This file
├── data/                  # Directory for data files (created on first run)
└── logs/                  # Directory for log files (created on first run)
```

## Quick Start

### 1. Build the Docker Image

```powershell
# Build the image using docker-compose
docker-compose build

# Or build directly with Docker
docker build -t langchain-agent:latest .
```

### 2. Run the Agent

**Interactive Mode:**
```powershell
# Run in interactive mode
docker-compose run --rm langchain-agent

# Or with Docker directly
docker run -it --rm `
  -e OLLAMA_HOST=http://host.docker.internal:11434 `
  -e OLLAMA_MODEL=mistral `
  --add-host=host.docker.internal:host-gateway `
  langchain-agent:latest
```

**Run Tests:**
```powershell
# Run built-in tests
docker-compose run --rm langchain-agent python agent.py test
```

**Single Query:**
```powershell
# Ask a single question
docker-compose run --rm langchain-agent python agent.py "What is Python?"
```

### 3. Run as a Service

```powershell
# Start the service in detached mode
docker-compose up -d

# View logs
docker-compose logs -f

# Stop the service
docker-compose down
```

## Configuration

### Environment Variables

Configure the agent using environment variables in [docker-compose.yaml](docker-compose.yaml):

- `OLLAMA_HOST`: URL of your Ollama server (default: `http://host.docker.internal:11434`)
- `OLLAMA_MODEL`: Ollama model name (default: `mistral`)
- `PYTHONUNBUFFERED`: Python output buffering (default: `1`)

### Customizing the Agent

Edit [agent.py](agent.py) to customize the agent's behavior:

- Modify the `temperature` parameter to adjust response creativity
- Add custom tools and functions
- Implement more complex agent chains
- Add memory and conversation history

## Development

### Editing the Agent

The agent script is mounted as a volume, so you can edit it on your host and changes will be reflected immediately:

```powershell
# Edit agent.py in your favorite editor
code agent.py

# Restart the container to apply changes
docker-compose restart
```

### Installing Additional Dependencies

1. Add the package to [requirements.txt](requirements.txt)
2. Rebuild the image:
   ```powershell
   docker-compose build
   ```

### Debugging

**Check if Ollama is accessible from the container:**
```powershell
docker-compose run --rm langchain-agent curl http://host.docker.internal:11434
```

**View detailed logs:**
```powershell
docker-compose logs -f langchain-agent
```

**Access container shell:**
```powershell
docker-compose run --rm langchain-agent bash
```

## Troubleshooting

### Connection Refused to Ollama

**Problem:** Agent can't connect to Ollama on the host.

**Solutions:**
1. Verify Ollama is running on Windows:
   ```powershell
   # Check if Ollama is responding
   curl http://localhost:11434
   ```

2. Ensure Ollama is listening on all interfaces:
   ```powershell
   # Set environment variable (Windows)
   $env:OLLAMA_HOST="0.0.0.0:11434"
   
   # Restart Ollama service
   ```

3. Check Windows Firewall settings to allow Docker to access port 11434

### Model Not Found

**Problem:** Ollama model not available.

**Solution:**
```powershell
# Pull the model
ollama pull mistral

# List available models
ollama list
```

### Permission Errors

**Problem:** Permission denied errors when writing to volumes.

**Solution:**
```powershell
# Create directories with proper permissions
mkdir data, logs

# Or remove volume mounts from docker-compose.yaml
```

## Example Usage

### Simple Query
```python
from agent import OllamaAgent

agent = OllamaAgent()
response = agent.simple_query("Explain Docker in simple terms.")
print(response)
```

### Chain with Context
```python
context = "The user is a beginner programmer."
response = agent.chain_query(
    "How do I get started with Python?",
    context=context
)
print(response)
```

## Advanced Features

### Adding Custom Tools

Edit [agent.py](agent.py) and add custom tools to the agent:

```python
from langchain.agents import Tool

def custom_calculator(input_str: str) -> str:
    """A simple calculator tool."""
    try:
        return str(eval(input_str))
    except:
        return "Invalid calculation"

tools = [
    Tool(
        name="Calculator",
        func=custom_calculator,
        description="Useful for mathematical calculations"
    )
]

# Initialize agent with tools
agent = initialize_agent(
    tools=tools,
    llm=self.llm,
    agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    verbose=True
)
```

### Using Different Models

To use a different Ollama model:

```powershell
# Pull the model
ollama pull codellama

# Update docker-compose.yaml or set environment variable
docker-compose run --rm -e OLLAMA_MODEL=codellama langchain-agent
```

## Cleanup

```powershell
# Stop and remove containers
docker-compose down

# Remove image
docker rmi langchain-agent:latest

# Remove volumes (this will delete data and logs)
docker-compose down -v
```

## Resources

- [LangChain Documentation](https://python.langchain.com/)
- [Ollama Documentation](https://github.com/ollama/ollama)
- [Docker Documentation](https://docs.docker.com/)
- [Mistral AI](https://mistral.ai/)

## License

MIT License - Feel free to use and modify as needed.
