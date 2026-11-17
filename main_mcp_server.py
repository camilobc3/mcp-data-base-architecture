import os
import logging
from dotenv import load_dotenv

load_dotenv()

from presentation.mcp.orchestrator import mcp

def main() -> None:
    logging.basicConfig(level=logging.INFO)
    port = int(os.getenv("MCP_PORT", 9000))
    print("=" * 40)
    print("Starting MCP Server...")
    print(f"MCP_PORT loaded: {port}")
    print(f"Transport: Streamable HTTP; endpoint: http://localhost:{port}/mcp")
    print("=" * 40)
    mcp.run(transport="http", host="0.0.0.0", port=port)


if __name__ == "__main__":
    main()
