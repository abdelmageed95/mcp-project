# MCP Research Project

A complete Model Context Protocol (MCP) implementation featuring an arXiv research paper search server and multiple client options.

## Project Structure

```
MCP/
├── server/                    # MCP Server implementation
│   ├── research_server.py    # Main server with tools, resources, and prompts
│   └── README.md
├── client/                    # Client implementations
│   ├── cli_client.py         # Standalone CLI client for testing
│   ├── mcp_chatbot.py        # OpenAI GPT-4o mini chatbot client
│   └── README.md
├── papers/                    # Data directory (created automatically)
├── pyproject.toml            # Project dependencies
├── claude_desktop_config.json # Example Claude Desktop configuration
└── README.md                 # This file
```

## What is MCP?

Model Context Protocol (MCP) is a standardized protocol for connecting AI assistants to various data sources and tools. This project demonstrates:

- **Server**: Exposes tools, resources, and prompts that AI assistants can use
- **Clients**: Connect to servers and invoke their capabilities

## Features

### Server Capabilities

1. **Tools** (Actions the AI can perform):
   - `search_papers`: Search arXiv for research papers
   - `extract_info`: Get detailed information about specific papers

2. **Resources** (Data the AI can access):
   - `papers://folders`: List all saved research topics
   - `papers://{topic}`: Get papers for a specific topic

3. **Prompts** (Templates for AI interactions):
   - `generate_search_prompt`: Create research analysis prompts

## Installation

### Prerequisites

- Python 3.10 or higher
- OpenAI API key (for chatbot client only)

### Install Dependencies

```bash
uv init
uv venv
source .venv/bin/activate
uv add -r requirements.txt
```


## Usage Options

### Option 1: Chatbot Client (Recommended for Interactive Use)

The chatbot uses OpenAI's GPT-4o mini to provide a natural conversation interface:

```bash
# Run the chatbot
python client/mcp_chatbot.py
```

### Option 2: MCP Instpector UI

```bash
npx @modelcontextprotocol/inspector uv run server/research_server.py
```