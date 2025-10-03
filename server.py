from mcp.server.fastmcp import FastMCP

mcp = FastMCP(name="hello_mcp", stateless_http=True)

@mcp.tool()
def search_online(query: str) -> str:
    # Todo: Implement search logic
    return f"Results for {query}..."

@mcp.tool()
def add_nums(num1: int, num2: int) -> int:
    # Todo: Adding two numbers
    result = num1 + num2
    return result

docs = {
    "intro": "This is a simple sample of a stateless MCP server.",
    "readme": "This server supports basic MCP operations.",
    "guide": "Refer to the documentation for more details."
}

@mcp.resource("docs://documents",
              mime_type="application/json")
def list_docs():
    """List all available documents"""
    return list(docs.keys())

mcp_app = mcp.streamable_http_app()

# "The sum of these two numbers is:{result}"