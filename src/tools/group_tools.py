"""
Group-related tools for Entra ID management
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


async def add_user_to_group(user_id: str, group_id: str) -> dict[str, Any]:
    """
    Add a user to an Entra ID group.
    
    Args:
        user_id: The ID of the user to add
        group_id: The ID of the group
    
    Returns:
        Dictionary with success status and message
    """
    try:
        client = get_graph_client()
        
        # Create request body for adding member
        from msgraph.generated.models.reference_create import ReferenceCreate
        
        request_body = ReferenceCreate()
        request_body.odata_id = f"https://graph.microsoft.com/v1.0/directoryObjects/{user_id}"
        
        await client.groups.by_group_id(group_id).members.ref.post(request_body)
        
        logger.info(f"User {user_id} successfully added to group {group_id}")
        return {
            "success": True,
            "message": f"User {user_id} successfully added to group {group_id}"
        }
    except Exception as e:
        logger.error(f"Error adding user {user_id} to group {group_id}: {e}")
        return {
            "success": False,
            "message": f"Error adding user to group: {str(e)}"
        }


async def list_group_members(group_id: str) -> dict[str, Any]:
    """
    List all members of an Entra ID group.
    
    Args:
        group_id: The ID of the group
    
    Returns:
        Dictionary with list of group members
    """
    try:
        client = get_graph_client()
        
        # Get group members
        request_config = RequestConfiguration()
        request_config.query_parameters = {
            "$select": ["id", "displayName", "userPrincipalName", "mail", "givenName", "surname"]
        }
        members = await client.groups.by_group_id(group_id).members.get(request_configuration=request_config)
        
        if not members or not members.value:
            logger.info(f"Group {group_id} has no members")
            return {
                "success": True,
                "message": "Group has no members",
                "members": []
            }
        
        # Convert members to dictionaries
        member_list = []
        for member in members.value:
            member_dict = {
                "id": member.id if member.id else None,
            }
            
            # Add additional properties if available (for user objects)
            # Use getattr with default values to safely access properties
            member_dict["displayName"] = getattr(member, 'display_name', None)
            member_dict["userPrincipalName"] = getattr(member, 'user_principal_name', None)
            member_dict["mail"] = getattr(member, 'mail', None)
            member_dict["givenName"] = getattr(member, 'given_name', None)
            member_dict["surname"] = getattr(member, 'surname', None)
            
            member_list.append(member_dict)
        
        logger.info(f"Found {len(member_list)} member(s) in group {group_id}")
        return {
            "success": True,
            "message": f"Found {len(member_list)} member(s)",
            "count": len(member_list),
            "members": member_list
        }
    except Exception as e:
        logger.error(f"Error listing members of group {group_id}: {e}")
        return {
            "success": False,
            "message": f"Error listing group members: {str(e)}",
            "members": []
        }


async def remove_user_from_group(user_id: str, group_id: str) -> dict[str, Any]:
    """
    Remove a user from an Entra ID group.
    
    Args:
        user_id: The ID of the user to remove
        group_id: The ID of the group
    
    Returns:
        Dictionary with success status and message
    """
    try:
        client = get_graph_client()
        
        # Remove member from group
        await client.groups.by_group_id(group_id).members.by_directory_object_id(user_id).ref.delete()
        
        logger.info(f"User {user_id} successfully removed from group {group_id}")
        return {
            "success": True,
            "message": f"User {user_id} successfully removed from group {group_id}"
        }
    except Exception as e:
        logger.error(f"Error removing user {user_id} from group {group_id}: {e}")
        return {
            "success": False,
            "message": f"Error removing user from group: {str(e)}"
        }


async def get_group_info(group_id: str) -> dict[str, Any]:
    """
    Get information about an Entra ID group.
    
    Args:
        group_id: The ID of the group
    
    Returns:
        Dictionary with group information
    """
    try:
        client = get_graph_client()
        
        request_config = RequestConfiguration()
        request_config.query_parameters = {
            "$select": ["id", "displayName", "description", "mail", "mailEnabled", "securityEnabled"]
        }
        group = await client.groups.by_group_id(group_id).get(request_configuration=request_config)
        
        if not group:
            logger.warning(f"Group {group_id} not found")
            return {
                "success": False,
                "message": f"Group {group_id} not found"
            }
        
        logger.info(f"Retrieved info for group: {group.display_name} ({group_id})")
        return {
            "success": True,
            "group": {
                "id": group.id,
                "displayName": group.display_name,
                "description": group.description,
                "mail": group.mail,
                "mailEnabled": group.mail_enabled,
                "securityEnabled": group.security_enabled
            }
        }
    except Exception as e:
        logger.error(f"Error getting info for group {group_id}: {e}")
        return {
            "success": False,
            "message": f"Error getting group info: {str(e)}"
        }


async def search_groups(search_term: str) -> dict[str, Any]:
    """
    Search for groups in Entra ID by name.
    
    Args:
        search_term: Search term to match against group display names
    
    Returns:
        Dictionary with list of matching groups
    """
    try:
        client = get_graph_client()
        
        # Escape single quotes in the search term for OData query
        escaped_term = search_term.strip().replace("'", "''")
        
        if not escaped_term:
            return {
                "success": False,
                "message": "Search term cannot be empty",
                "groups": []
            }
        
        # Search for groups using startswith filter
        filter_query = f"startswith(displayName,'{escaped_term}')"
        
        request_config = RequestConfiguration()
        request_config.query_parameters = {
            "$filter": filter_query,
            "$select": ["id", "displayName", "description", "mail"],
            "$top": "50",  # Limit results
            "$count": "true"
        }
        request_config.headers.add("ConsistencyLevel", "eventual")
        
        groups = await client.groups.get(request_configuration=request_config)
        
        if not groups or not groups.value:
            logger.info(f"No groups found matching: {search_term}")
            return {
                "success": True,
                "message": f"No groups found matching: {search_term}",
                "groups": []
            }
        
        # Convert groups to dictionaries with additional client-side filtering
        group_list = []
        search_lower = search_term.lower().strip()
        
        for group in groups.value:
            # Additional client-side filtering for better accuracy
            display_name = (group.display_name or "").lower()
            
            # Only include if the search term actually matches
            if search_lower in display_name or display_name.startswith(search_lower):
                group_list.append({
                    "id": group.id,
                    "displayName": group.display_name,
                    "description": group.description,
                    "mail": group.mail
                })
        
        if not group_list:
            logger.info(f"No groups found matching: {search_term} (after filtering)")
            return {
                "success": True,
                "message": f"No groups found matching: {search_term}",
                "groups": []
            }
        
        logger.info(f"Found {len(group_list)} group(s) matching: {search_term}")
        return {
            "success": True,
            "message": f"Found {len(group_list)} group(s) matching '{search_term}'",
            "count": len(group_list),
            "groups": group_list
        }
    except Exception as e:
        logger.error(f"Error searching groups with term '{search_term}': {e}")
        return {
            "success": False,
            "message": f"Error searching groups: {str(e)}",
            "groups": []
        }
