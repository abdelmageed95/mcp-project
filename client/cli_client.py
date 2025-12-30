"""
CLI Client for MCP Research Server

This client demonstrates how to connect to and interact with the MCP Research Server.
It provides a command-line interface for testing the server's functionality.
"""

import asyncio
import json
from contextlib import AsyncExitStack
from typing import Optional
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class ResearchClient:
    """Client for interacting with the Research MCP Server."""

    def __init__(self):
        self.session: Optional[ClientSession] = None
        self.exit_stack = AsyncExitStack()

    async def connect(self, server_script_path: str):
        """
        Connect to the MCP server.

        Args:
            server_script_path: Path to the server script
        """
        print(f"Connecting to server: {server_script_path}")

        # Set up server parameters for stdio communication
        server_params = StdioServerParameters(
            command="python",
            args=[server_script_path],
            env=None
        )

        # Use AsyncExitStack to manage context managers
        stdio_transport = await self.exit_stack.enter_async_context(
            stdio_client(server_params)
        )
        read, write = stdio_transport

        self.session = await self.exit_stack.enter_async_context(
            ClientSession(read, write)
        )

        # Initialize the session
        await self.session.initialize()
        print("Connected to Research MCP Server successfully!\n")

    async def list_tools(self):
        """List all available tools from the server."""
        if not self.session:
            print("Not connected to server. Call connect() first.")
            return

        tools = await self.session.list_tools()
        print("Available Tools:")
        print("-" * 50)
        for tool in tools.tools:
            print(f"\nTool: {tool.name}")
            print(f"Description: {tool.description}")
            if hasattr(tool, 'inputSchema'):
                print(f"Parameters: {json.dumps(tool.inputSchema, indent=2)}")
        print()

    async def list_resources(self):
        """List all available resources from the server."""
        if not self.session:
            print("Not connected to server. Call connect() first.")
            return

        resources = await self.session.list_resources()
        print("Available Resources:")
        print("-" * 50)
        for resource in resources.resources:
            print(f"\nResource: {resource.uri}")
            print(f"Name: {resource.name}")
            print(f"Description: {resource.description}")
        print()

    async def list_prompts(self):
        """List all available prompts from the server."""
        if not self.session:
            print("Not connected to server. Call connect() first.")
            return

        prompts = await self.session.list_prompts()
        print("Available Prompts:")
        print("-" * 50)
        for prompt in prompts.prompts:
            print(f"\nPrompt: {prompt.name}")
            print(f"Description: {prompt.description}")
        print()

    async def search_papers(self, topic: str, max_results: int = 5):
        """
        Call the search_papers tool.

        Args:
            topic: Research topic to search for
            max_results: Maximum number of papers to retrieve
        """
        if not self.session:
            print("Not connected to server. Call connect() first.")
            return

        print(f"Searching for papers on: {topic}")
        print(f"Max results: {max_results}\n")

        result = await self.session.call_tool(
            "search_papers",
            arguments={"topic": topic, "max_results": max_results}
        )

        print("Search Results:")
        print("-" * 50)
        for content in result.content:
            if hasattr(content, 'text'):
                try:
                    # Try to parse as JSON
                    paper_ids = json.loads(content.text)
                    print(f"Found {len(paper_ids)} papers:")
                    for paper_id in paper_ids:
                        print(f"  - {paper_id}")
                except json.JSONDecodeError:
                    # If not JSON, just print the text
                    print(content.text)
        print()

    async def extract_info(self, paper_id: str):
        """
        Call the extract_info tool.

        Args:
            paper_id: ID of the paper to extract information for
        """
        if not self.session:
            print("Not connected to server. Call connect() first.")
            return

        print(f"Extracting information for paper: {paper_id}\n")

        result = await self.session.call_tool(
            "extract_info",
            arguments={"paper_id": paper_id}
        )

        print("Paper Information:")
        print("-" * 50)
        for content in result.content:
            if hasattr(content, 'text'):
                try:
                    paper_info = json.loads(content.text)
                    print(json.dumps(paper_info, indent=2))
                except json.JSONDecodeError:
                    print(content.text)
        print()

    async def get_resource(self, uri: str):
        """
        Read a resource from the server.

        Args:
            uri: URI of the resource to read
        """
        if not self.session:
            print("Not connected to server. Call connect() first.")
            return

        print(f"Reading resource: {uri}\n")

        result = await self.session.read_resource(uri)

        print("Resource Content:")
        print("-" * 50)
        for content in result.contents:
            if hasattr(content, 'text'):
                print(content.text)
        print()

    async def close(self):
        """Close the connection to the server."""
        await self.exit_stack.aclose()
        print("Connection closed.")


async def main():
    """Main function demonstrating client usage."""
    # Path to the server script
    server_path = "server/research_server.py"

    # Create client
    client = ResearchClient()

    try:
        # Connect to server
        await client.connect(server_path)

        # List available tools, resources, and prompts
        await client.list_tools()
        await client.list_resources()
        await client.list_prompts()

        # Example: Search for papers
        print("EXAMPLE: Searching for papers on 'machine learning'")
        await client.search_papers("machine learning", max_results=3)

        # Example: Get available folders resource
        print("EXAMPLE: Getting available folders")
        await client.get_resource("papers://folders")

        # Example: Extract info for a specific paper (you would use an actual paper ID)
        # await client.extract_info("2103.00020")

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await client.close()


if __name__ == "__main__":
    print("MCP Research Client")
    print("=" * 50 + "\n")
    asyncio.run(main())
