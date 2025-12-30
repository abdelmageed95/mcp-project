# MCP Research Server

An MCP (Model Context Protocol) server that provides tools for searching and managing arXiv research papers.

## Features

### Tools

1. **search_papers** - Search for papers on arXiv by topic
   - Parameters:
     - `topic` (string): Research topic to search for
     - `max_results` (int, default=5): Maximum number of papers to retrieve
   - Returns: List of paper IDs

2. **extract_info** - Extract detailed information about a specific paper
   - Parameters:
     - `paper_id` (string): The arXiv paper ID
   - Returns: JSON object with paper details (title, authors, summary, etc.)

### Resources

1. **papers://folders** - List all available topic folders with saved papers

2. **papers://{topic}** - Get detailed information about all papers for a specific topic
   - URI parameter: `topic` - The research topic name

### Prompts

1. **generate_search_prompt** - Generate a comprehensive research prompt for Claude
   - Parameters:
     - `topic` (string): Research area
     - `num_papers` (int, default=5): Number of papers to analyze

## Running the Server

The server can be run standalone for testing:

```bash
python server/research_server.py
```

## Data Storage

Papers are stored in the `papers/` directory, organized by topic:

```
papers/
├── machine_learning/
│   └── papers_info.json
├── quantum_computing/
│   └── papers_info.json
└── ...
```

## Integration

This server is designed to be used with:
- Claude Desktop (see root README for configuration)
- Custom MCP clients (see `client/cli_client.py` for example)
