
from django.db import models
from datetime import datetime
# create your models here
class HandshakeToken(models.Model):
    handshake_token = models.CharField(max_length=500)
    platform_key = models.CharField(max_length=200)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def is_expired(self):
        """Check if the handshake token has expired"""
        from django.utils.timezone import now
        return now() > self.expires_at
    
    def __str__(self):
        return f"Handshake Token (Expires: {self.expires_at})"


class AccessToken(models.Model):
    """
    Model to store access and refresh tokens after successful handshake.
    These tokens are for actual API access.
    """
    access_token = models.CharField(max_length=500)
    refresh_token = models.CharField(max_length=500)
    token_type = models.CharField(max_length=50)
    expires_at = models.DateTimeField()
    platform_name = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def is_expired(self):
        """Check if access token has expired"""
        from django.utils.timezone import now
        return now() > self.expires_at
    
    def __str__(self):
        return f"Access Token (Expires: {self.expires_at})"