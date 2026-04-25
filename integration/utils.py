import requests
import logging
from django.conf import settings
from datetime import datetime
from django.utils import timezone

# Set up logging
logger = logging.getLogger(__name__)

class AfyanalyticsAPI:
    def __init__(self):
        """Initialize with credentials from settings"""
        self.base_url = settings.API_BASE_URL
        self.platform_name = settings.PLATFORM_NAME
        self.platform_key = settings.PLATFORM_KEY
        self.platform_secret = settings.PLATFORM_SECRET
        self.callback_url = settings.CALLBACK_URL
    
    def initiate_handshake(self):
        endpoint = f"{self.base_url}/initiate-handshake"
        
        # Prepare the request body as specified in the documentation
        request_body = {
            "platform_name": self.platform_name,
            "platform_key": self.platform_key,
            "platform_secret": self.platform_secret,
            "callback_url": self.callback_url
        }
        
        logger.info(f"Initiating handshake with {endpoint}")
        logger.info(f"Request body: {request_body}")
        
        try:
            response = requests.post(
                endpoint,
                json=request_body,
                headers={"Content-Type": "application/json"},
                timeout=30  # 30 second timeout
            )
            
            # Log the response for debugging
            logger.info(f"Response status code: {response.status_code}")
            logger.info(f"Response body: {response.text}")
            
            # Raise exception for bad status codes
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error initiating handshake: {str(e)}")
            raise Exception(f"Handshake initiation failed: {str(e)}")
    
    def complete_handshake(self, handshake_token):
        endpoint = f"{self.base_url}/complete-handshake"
        
        # Prepare the request body as specified in the documentation
        request_body = {
            "handshake_token": handshake_token,
            "platform_key": self.platform_key
        }
        
        logger.info(f"Completing handshake at {endpoint}")
        logger.info(f"Using handshake token: {handshake_token[:20]}...")
        
        try:
            response = requests.post(
                endpoint,
                json=request_body,
                headers={"Content-Type": "application/json"},
                timeout=30
            )
            
            logger.info(f"Response status code: {response.status_code}")
            logger.info(f"Response body: {response.text}")
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error completing handshake: {str(e)}")
            raise Exception(f"Handshake completion failed: {str(e)}")