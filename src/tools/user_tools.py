"""
User-related tools for Entra ID management
"""

from typing import Any
import logging
import sys
from pathlib import Path

# Add parent directory to path to import graph_client
sys.path.insert(0, str(Path(__file__).parent.parent))

from kiota_abstractions.base_request_configuration import RequestConfiguration
from graph_client import get_graph_client

logger = logging.getLogger(__name__)


async def find_user_by_name(name: str) -> dict[str, Any]:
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
    try:
        client = get_graph_client()
        
        # Escape single quotes in the name for OData query
        escaped_name = name.strip().replace("'", "''")
        
        if not escaped_name:
            return {
                "success": False,
                "message": "Search term cannot be empty",
                "users": []
            }
        
        # Build a comprehensive filter that searches in multiple fields
        # Using contains() for displayName and startswith() for givenName and surname
        # This provides flexible matching while keeping results relevant
        request_config = RequestConfiguration()
        request_config.query_parameters = {
            "$filter": (
                f"startswith(displayName, '{escaped_name}') or "
                f"startswith(givenName, '{escaped_name}') or "
                f"startswith(surname, '{escaped_name}')"
            ),
            "$select": ["id", "displayName", "userPrincipalName", "givenName", "surname", "mail", "jobTitle"],
            "$top": "50",  # Limit results to avoid overwhelming responses
            "$count": "true"
        }
        request_config.headers.add("ConsistencyLevel", "eventual")
        
        users = await client.users.get(request_configuration=request_config)
        
        if not users or not users.value:
            logger.info(f"No users found matching: {name}")
            return {
                "success": True,
                "message": f"No users found matching: {name}",
                "users": []
            }
        
        # Convert users to dictionaries and filter for better relevance
        user_list = []
        search_lower = name.lower().strip()
        
        for user in users.value:
            # Additional client-side filtering for better accuracy
            # Check if search term appears in any of the name fields
            display_name = (user.display_name or "").lower()
            given_name = (user.given_name or "").lower()
            surname = (user.surname or "").lower()
            
            # Only include if the search term actually matches
            if (search_lower in display_name or 
                search_lower in given_name or 
                search_lower in surname or
                display_name.startswith(search_lower) or
                given_name.startswith(search_lower) or
                surname.startswith(search_lower)):
                
                user_list.append({
                    "id": user.id,
                    "displayName": user.display_name,
                    "userPrincipalName": user.user_principal_name,
                    "givenName": user.given_name,
                    "surname": user.surname,
                    "mail": user.mail,
                    "jobTitle": user.job_title
                })
        
        if not user_list:
            logger.info(f"No users found matching: {name} (after filtering)")
            return {
                "success": True,
                "message": f"No users found matching: {name}",
                "users": []
            }
        
        logger.info(f"Found {len(user_list)} user(s) matching: {name}")
        return {
            "success": True,
            "message": f"Found {len(user_list)} user(s) matching '{name}'",
            "count": len(user_list),
            "users": user_list
        }
    except Exception as e:
        logger.error(f"Error finding user: {e}")
        return {
            "success": False,
            "message": f"Error finding user: {str(e)}",
            "users": []
        }
