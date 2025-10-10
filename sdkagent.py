from agents import Agent, Runner, AsyncOpenAI, OpenAIChatCompletionsModel, function_tool
from agents.run import RunConfig
from dotenv import load_dotenv, find_dotenv
from agents.mcp import MCPServerStreamableHttp, MCPServerStreamableHttpParams
import asyncio
import os

load_dotenv()

# URL of our standalone MCP server (from shared_mcp_server)
MCP_SERVER_URL = "http://localhost:8000/mcp/" # Ensure this matches your running server

gemini_api_key = os.getenv("gemini_api")

#Reference: https://ai.google.dev/gemini-api/docs/openai
external_client = AsyncOpenAI(
    api_key=gemini_api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

model = OpenAIChatCompletionsModel(
    model="gemini-2.0-flash",
    openai_client=external_client
)

config = RunConfig(
    model=model,
    model_provider=external_client,
    tracing_disabled=True
)

@function_tool
def multiply_tool(a:int, b:int) -> int:
    """ Multiply two numbers """
    return a * b

async def main():
    mcp_params = MCPServerStreamableHttpParams(url=MCP_SERVER_URL)
    print(f"\nMCPServerStreamableHttpParams configured for URL: {mcp_params.get('url')}\n")

    async with MCPServerStreamableHttp(params=mcp_params, name="MySharedMCPServerClient") as mcp_server_client:
        print(f"\nMCPServerStreamableHttp client '{mcp_server_client.name}' created and entered context.")
        print("\nThe SDK will use this client to interact with the MCP server.")

        
        try:
            Assistant: Agent = Agent(
            name="Assistant", 
            instructions="You are a helpful assistant",
            model=model,
            mcp_servers=[mcp_server_client],
            tools=[multiply_tool]
        )
            print(f"Agent '{Assistant.name}' initialized with MCP server: '{mcp_server_client.name}'.")

            # print(f"Attempting to explicitly list tools from '{mcp_server_client.name}'...")
            # tools = await mcp_server_client.list_tools()
            # print(f"Tools: {tools}")


            print("\n\nRunning a simple agent interaction...")
            result = await Runner.run(
                    Assistant, 
                    "What is the weather in Islamabad", 
                    run_config=config
            )
            print(f"\n\n[AGENT RESPONSE]: {result.final_output}")
        
        except Exception as e:
            print(f"An error occured during agent setup: {e}")

if __name__ == "__main__":
    asyncio.run(main())