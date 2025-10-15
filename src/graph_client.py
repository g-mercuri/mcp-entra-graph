"""
Microsoft Graph Client initialization and management
"""

import os
import logging
from typing import Optional
from pathlib import Path
from dotenv import load_dotenv
from msgraph import GraphServiceClient
from azure.identity import ClientSecretCredential

logger = logging.getLogger(__name__)

# Graph API client (will be initialized with credentials)
_graph_client: Optional[GraphServiceClient] = None


def initialize_environment():
    """Load environment variables from .env file"""
    env_path = Path(__file__).parent.parent / '.env'
    if env_path.exists():
        load_dotenv(env_path)
        logger.info("Loaded environment variables from .env file")
    else:
        logger.warning("No .env file found, using system environment variables")


def get_graph_client() -> GraphServiceClient:
    """Initialize and return the Microsoft Graph client"""
    global _graph_client
    
    if _graph_client is None:
        # Get credentials from environment variables
        tenant_id = os.getenv("AZURE_TENANT_ID")
        client_id = os.getenv("AZURE_CLIENT_ID")
        client_secret = os.getenv("AZURE_CLIENT_SECRET")
        
        if not all([tenant_id, client_id, client_secret]):
            error_msg = (
                "Missing required environment variables. Please ensure the following are set:\n"
                "- AZURE_TENANT_ID\n"
                "- AZURE_CLIENT_ID\n"
                "- AZURE_CLIENT_SECRET\n\n"
                "You can set them in a .env file or as system environment variables."
            )
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        try:
            # Create credential
            credential = ClientSecretCredential(
                tenant_id=tenant_id,
                client_id=client_id,
                client_secret=client_secret
            )
            
            # Initialize Graph client
            _graph_client = GraphServiceClient(credential)
            logger.info("Successfully initialized Microsoft Graph client")
        except Exception as e:
            logger.error(f"Failed to initialize Graph client: {e}")
            raise
    
    return _graph_client
