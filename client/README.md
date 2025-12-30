# MCP Research Clients

Multiple client implementations for interacting with the MCP Research Server.

## Available Clients

### 1. CLI Client (`cli_client.py`)
A testing client that demonstrates basic MCP interactions - lists tools, searches papers, and displays results.

### 2. Chatbot Client (`mcp_chatbot.py`)
An interactive chatbot powered by OpenAI's GPT-4o mini that can search papers and answer questions naturally using conversational language.

## Purpose

These clients demonstrate how to:
- Connect to an MCP server
- List available tools, resources, and prompts
- Call tools with parameters
- Read resources
- Handle responses
- Integrate MCP with AI models (OpenAI)

## Usage

### CLI Client

Run the basic testing client:

```bash
python client/cli_client.py
```

This will:
1. Connect to the research server
2. List all available tools, resources, and prompts
3. Run example searches
4. Display results

### Chatbot Client

**Setup:**
1. add your OpenAI API key into `.env`
```
OPENAI_API_KEY=your-actual-api-key-here
```

2. Run the chatbot:
```bash
python client/mcp_chatbot.py
```

#### Example Conversation

```
You: Search for papers about quantum computing and summarize the top 3

  [Tool] Calling search_papers with {'topic': 'quantum computing', 'max_results': 3}

