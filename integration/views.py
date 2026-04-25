
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone
import json
import logging
from datetime import datetime, timedelta

from .models import HandshakeToken, AccessToken
from .utils import AfyanalyticsAPI
# create your views here
logger = logging.getLogger(__name__)

@csrf_exempt
@require_http_methods(["GET", "POST"])
def initiate_handshake_view(request):
    if request.method == "GET":
        return render(request, "integration/initiate.html")
    
    try:
        # Create API client instance
        api_client = AfyanalyticsAPI()
        
        # Step 1: Initiate handshake with Afyanalytics
        response = api_client.initiate_handshake()
        
        if response.get("success"):
            data = response.get("data", {})
            handshake_token = data.get("handshake_token")
            expires_at_str = data.get("expires_at")
            expires_in_seconds = data.get("expires_in_seconds")
            
            # Parse expires_at from string to datetime
            # The API returns ISO format datetime string
            expires_at = datetime.fromisoformat(expires_at_str.replace('Z', '+00:00'))
            
            # Store the handshake token in database
            handshake_obj = HandshakeToken.objects.create(
                handshake_token=handshake_token,
                platform_key=api_client.platform_key,
                expires_at=expires_at
            )
            
            logger.info(f"Handshake initiated successfully! Token stored with ID: {handshake_obj.id}")
            logger.info(f"Token expires at: {expires_at}")
            
            # Return success response
            return JsonResponse({
                "success": True,
                "message": "Handshake initiated successfully",
                "data": {
                    "handshake_token": handshake_token,
                    "expires_at": expires_at_str,
                    "expires_in_seconds": expires_in_seconds,
                    "stored_in_db": True
                }
            })
        else:
            return JsonResponse({
                "success": False,
                "error": response.get("message", "Unknown error")
            }, status=400)
            
    except Exception as e:
        logger.error(f"Handshake initiation error: {str(e)}")
        return JsonResponse({
            "success": False,
            "error": str(e)
        }, status=500)


@csrf_exempt
@require_http_methods(["GET", "POST"])
def complete_handshake_view(request):
    if request.method == "GET":
        return render(request, "integration/complete.html")
    
    try:
        if request.content_type == 'application/json':
            data = json.loads(request.body)
            handshake_token = data.get("handshake_token")
        else:
            handshake_token = request.POST.get("handshake_token")
        
        if not handshake_token:
            return JsonResponse({
                "success": False,
                "error": "handshake_token is required"
            }, status=400)
        
        # Check if token still valid that we have
        try:
            stored_token = HandshakeToken.objects.get(handshake_token=handshake_token)
            
            if stored_token.is_expired():
                return JsonResponse({
                    "success": False,
                    "error": "Handshake token has expired! Please initiate a new handshake.",
                    "expired_at": stored_token.expires_at.isoformat(),
                    "current_time": timezone.now().isoformat()
                }, status=400)
                
            logger.info(f"Valid token found. Expires at: {stored_token.expires_at}")
            
        except HandshakeToken.DoesNotExist:
            logger.warning(f"Token {handshake_token[:20]}... not found in database")
            # Even if not stored, still try to complete handshake
            # The API will validate the token
        
        # Create API client and complete handshake
        api_client = AfyanalyticsAPI()
        response = api_client.complete_handshake(handshake_token)
        
        if response.get("success"):
            data = response.get("data", {})
            
            # Store the access token for future use
            expires_at = datetime.fromisoformat(
                data.get("expires_at").replace('Z', '+00:00')
            )
            
            access_token_obj = AccessToken.objects.create(
                access_token=data.get("access_token"),
                refresh_token=data.get("refresh_token"),
                token_type=data.get("token_type"),
                expires_at=expires_at,
                platform_name=data.get("platform_name")
            )
            
            logger.info(f"Handshake completed successfully! Access token stored with ID: {access_token_obj.id}")
            logger.info(f"Access token expires at: {expires_at}")
            
            return JsonResponse({
                "success": True,
                "message": "Handshake completed successfully! You now have access to the API.",
                "data": {
                    "token_type": data.get("token_type"),
                    "expires_at": data.get("expires_at"),
                    "expires_in_seconds": data.get("expires_in_seconds"),
                    "platform_name": data.get("platform_name"),
                    "access_token_stored": True,
                    # We don't return the actual tokens for security
                    # But we show they were received
                    "access_token_received": True,
                    "refresh_token_received": True
                }
            })
        else:
            return JsonResponse({
                "success": False,
                "error": response.get("message", "Unknown error")
            }, status=400)
            
    except Exception as e:
        logger.error(f"Handshake completion error: {str(e)}")
        return JsonResponse({
            "success": False,
            "error": str(e)
        }, status=500)


def handshake_status_view(request):
    """
    View to check the status of handshakes and tokens.
    Useful for debugging and monitoring.
    """
    
    # Get the handshake token from query parameters
    handshake_token = request.GET.get("handshake_token")
    
    data = {
        "active_handshake_tokens": [],
        "active_access_tokens": [],
        "recent_handshakes_count": 0,
        "recent_access_tokens_count": 0
    }
    
    # Get recent active handshake tokens (not expired)
    active_handshakes = HandshakeToken.objects.filter(
        expires_at__gt=timezone.now()
    ).order_by('-created_at')[:10]
    
    for token in active_handshakes:
        data["active_handshake_tokens"].append({
            "id": token.id,
            "token_preview": f"{token.handshake_token[:30]}...",
            "expires_at": token.expires_at.isoformat(),
            "is_expired": token.is_expired(),
            "created_at": token.created_at.isoformat()
        })
    
    # Get recent access tokens
    recent_access = AccessToken.objects.all().order_by('-created_at')[:10]
    data["recent_access_tokens_count"] = AccessToken.objects.count()
    
    for token in recent_access:
        data["active_access_tokens"].append({
            "id": token.id,
            "token_type": token.token_type,
            "expires_at": token.expires_at.isoformat(),
            "is_expired": token.is_expired(),
            "platform_name": token.platform_name,
            "created_at": token.created_at.isoformat()
        })
    
    data["recent_handshakes_count"] = HandshakeToken.objects.count()
    
    # If checking a specific handshake token
    if handshake_token:
        try:
            token = HandshakeToken.objects.get(handshake_token=handshake_token)
            data["specific_token"] = {
                "exists": True,
                "expires_at": token.expires_at.isoformat(),
                "is_expired": token.is_expired(),
                "time_remaining_seconds": (
                    (token.expires_at - timezone.now()).total_seconds() 
                    if not token.is_expired() else 0
                )
            }
        except HandshakeToken.DoesNotExist:
            data["specific_token"] = {"exists": False}
    
    return JsonResponse(data)