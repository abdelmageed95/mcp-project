"""
MCP Chatbot Client with OpenAI GPT-4o Mini

A conversational chatbot that connects to the MCP Research Server
and uses OpenAI's GPT-4o mini to interact naturally with the tools.
"""

import asyncio
import json
import os
from contextlib import AsyncExitStack
from typing import Optional, List, Dict, Any
from dotenv import load_dotenv
from openai import OpenAI
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Load environment variables from .env file
load_dotenv()


class MCPChatbot:
    """Chatbot that uses OpenAI GPT-4o mini with MCP server integration."""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the chatbot.

        Args:
            api_key: OpenAI API key (if not provided, uses OPENAI_API_KEY)
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError(
                "OpenAI API key required. Set OPENAI_API_KEY environment "
                "variable or pass api_key parameter."
            )

        self.client = OpenAI(api_key=self.api_key)
        self.session: Optional[ClientSession] = None
        self.available_tools: List[Dict[str, Any]] = []
        self.conversation_history: List[Dict[str, Any]] = []
        self.exit_stack = AsyncExitStack()

    async def connect_to_server(self, server_script_path: str):
        """
        Connect to the MCP server.

        Args:
            server_script_path: Path to the server script
        """
        print(f"Connecting to MCP server: {server_script_path}")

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
        print("Initializing session...")
        await self.session.initialize()
        print("Session initialized!")

        # Load available tools from server
        print("Loading tools...")
        await self._load_tools()

        print(f"Connected! Loaded {len(self.available_tools)} tools.\n")

    async def _load_tools(self):
        """Load and convert MCP tools to OpenAI function format."""
        if not self.session:
            return

        tools_response = await self.session.list_tools()

        self.available_tools = []
        for tool in tools_response.tools:
            # Convert MCP tool schema to OpenAI function schema
            openai_tool = {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description or "",
                    "parameters": (
                        tool.inputSchema
                        if hasattr(tool, 'inputSchema')
                        else {"type": "object", "properties": {}}
                    )
                }
            }
            self.available_tools.append(openai_tool)

    async def call_mcp_tool(
        self, tool_name: str, arguments: Dict[str, Any]
    ) -> str:
        """
        Call an MCP tool and return the result.

        Args:
            tool_name: Name of the tool to call
            arguments: Arguments for the tool

        Returns:
            Tool result as a string
        """
        if not self.session:
            return "Error: Not connected to MCP server"

        try:
            result = await self.session.call_tool(
                tool_name, arguments=arguments
            )

            # Extract text from result
            result_text = []
            for content in result.content:
                if hasattr(content, 'text'):
                    result_text.append(content.text)

            return (
                "\n".join(result_text)
                if result_text
                else "Tool executed successfully"
            )

        except Exception as e:
            return f"Error calling tool {tool_name}: {str(e)}"

    async def chat(self, user_message: str) -> str:
        """
        Send a message and get a response.

        Args:
            user_message: The user's message

        Returns:
            The assistant's response
        """
        # Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })

        # Make initial API call
        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=self.conversation_history,
            tools=self.available_tools if self.available_tools else None,
            tool_choice="auto"
        )

        assistant_message = response.choices[0].message

        # Handle tool calls
        while assistant_message.tool_calls:
            # Add assistant's message with tool calls to history
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_message.content,
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments
                        }
                    }
                    for tc in assistant_message.tool_calls
                ]
            })

            # Execute each tool call
            for tool_call in assistant_message.tool_calls:
                tool_name = tool_call.function.name
                tool_args = json.loads(tool_call.function.arguments)

                print(f"  [Tool] Calling {tool_name} with {tool_args}")

                # Call the MCP tool
                tool_result = await self.call_mcp_tool(tool_name, tool_args)

                # Add tool result to history
                self.conversation_history.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": tool_result
                })

            # Make another API call with tool results
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=self.conversation_history,
                tools=self.available_tools if self.available_tools else None,
                tool_choice="auto"
            )

            assistant_message = response.choices[0].message

        # Add final assistant message to history
        self.conversation_history.append({
            "role": "assistant",
            "content": assistant_message.content
        })

        return assistant_message.content

    async def close(self):
        """Close the connection to the MCP server."""
        await self.exit_stack.aclose()
        print("\nConnection closed.")


async def main():
    """Main function to run the chatbot."""
    print("=" * 60)
    print("MCP Research Chatbot (powered by GPT-4o mini)")
    print("=" * 60)
    print()

    # Check for API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("ERROR: OPENAI_API_KEY not found!")
        print()
        print("Please set it using one of these methods:")
        print("  1. Create a .env file with: OPENAI_API_KEY=your-api-key")
        print("  2. Export as environment variable:")
        print("     export OPENAI_API_KEY='your-api-key-here'")
        print()
        return

    server_path = "server/research_server.py"

    chatbot = MCPChatbot(api_key=api_key)

    try:
        # Connect to MCP server
        await chatbot.connect_to_server(server_path)

        print("Chatbot ready! Available commands:")
        print("  - Ask me to search for papers on any topic")
        print("  - Ask about specific paper IDs")
        print("  - Ask what topics are available")
        print("  - Type 'quit' or 'exit' to end the conversation")
        print()
        print("-" * 60)

        # Chat loop
        while True:
            try:
                user_input = input("\nYou: ").strip()

                if not user_input:
                    continue

                if user_input.lower() in ['quit', 'exit', 'bye']:
                    print("\nGoodbye!")
                    break

                print("\nAssistant: ", end="", flush=True)
                response = await chatbot.chat(user_input)
                print(response)
                print()
                print("-" * 60)

            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except EOFError:
                break

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

    finally:
        await chatbot.close()


if __name__ == "__main__":
    asyncio.run(main())
