"""Example usage and demonstration of MCP Hub."""

import asyncio
import logging
from mcp_hub.core.server import MCPHubServer
from mcp_hub.core.config import Settings


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


async def main():
    """Example usage of MCP Hub Server."""
    
    # Initialize server (loads from .env file)
    try:
        server = MCPHubServer()
        logger.info("MCP Hub Server initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize server: {e}")
        logger.info("Make sure to set up .env file with required credentials")
        return
    
    # Get server status
    status = server.get_status()
    logger.info(f"Server status: {status}")
    
    # Get authentication URLs
    try:
        github_url = server.get_github_auth_url()
        logger.info(f"GitHub OAuth URL: {github_url}")
    except Exception as e:
        logger.debug(f"GitHub URL not available: {e}")
    
    try:
        gmail_url = server.get_gmail_auth_url()
        logger.info(f"Gmail OAuth URL: {gmail_url}")
    except Exception as e:
        logger.debug(f"Gmail URL not available: {e}")
    
    try:
        notion_url = server.get_notion_auth_url()
        logger.info(f"Notion OAuth URL: {notion_url}")
    except Exception as e:
        logger.debug(f"Notion URL not available: {e}")


if __name__ == "__main__":
    asyncio.run(main())
