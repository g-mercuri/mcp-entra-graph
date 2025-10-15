"""
MCP Server for Microsoft Entra ID (Azure AD) User and Group Management
Uses FastMCP and Microsoft Graph API
"""

import logging
from fastmcp import FastMCP
from graph_client import initialize_environment
from tools import user_tools, group_tools

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
initialize_environment()

# Initialize FastMCP server
mcp = FastMCP("Entra ID Manager")


# Register user tools
@mcp.tool()
async def find_user_by_name(name: str) -> dict:
    """
    Find users in Entra ID by searching their name.
    Searches in displayName, givenName (first name), and surname (last name).
    Returns users where any of these fields contain the search term.
    
    Args:
        name: The name to search for (e.g., "Mario", "Rossi", "Mario Rossi")
             The search is case-insensitive and looks for partial matches.
    
    Returns:
        Dictionary with user information including id, displayName, userPrincipalName, etc.
    """
    return await user_tools.find_user_by_name(name)


# Register group tools
@mcp.tool()
async def add_user_to_group(user_id: str, group_id: str) -> dict:
    """
    Add a user to an Entra ID group.
    
    Args:
        user_id: The ID of the user to add
        group_id: The ID of the group
    
    Returns:
        Dictionary with success status and message
    """
    return await group_tools.add_user_to_group(user_id, group_id)


@mcp.tool()
async def list_group_members(group_id: str) -> dict:
    """
    List all members of an Entra ID group.
    
    Args:
        group_id: The ID of the group
    
    Returns:
        Dictionary with list of group members
    """
    return await group_tools.list_group_members(group_id)


@mcp.tool()
async def remove_user_from_group(user_id: str, group_id: str) -> dict:
    """
    Remove a user from an Entra ID group.
    
    Args:
        user_id: The ID of the user to remove
        group_id: The ID of the group
    
    Returns:
        Dictionary with success status and message
    """
    return await group_tools.remove_user_from_group(user_id, group_id)


@mcp.tool()
async def get_group_info(group_id: str) -> dict:
    """
    Get information about an Entra ID group.
    
    Args:
        group_id: The ID of the group
    
    Returns:
        Dictionary with group information
    """
    return await group_tools.get_group_info(group_id)


@mcp.tool()
async def search_groups(search_term: str) -> dict:
    """
    Search for groups in Entra ID by name.
    
    Args:
        search_term: Search term to match against group display names
    
    Returns:
        Dictionary with list of matching groups
    """
    return await group_tools.search_groups(search_term)


if __name__ == "__main__":
    # Run the MCP server with streamable HTTP transport
    logger.info("Starting Entra ID MCP Server with Streamable HTTP transport...")
    try:
        mcp.run(transport="streamable-http")
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Server error: {e}")
        raise
