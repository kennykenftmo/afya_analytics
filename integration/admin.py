# from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import HandshakeToken, AccessToken

@admin.register(HandshakeToken)
class HandshakeTokenAdmin(admin.ModelAdmin):
    list_display = ['id', 'handshake_token_preview', 'expires_at', 'is_expired_status', 'created_at']
    list_filter = ['created_at']
    search_fields = ['handshake_token']
    
    def handshake_token_preview(self, obj):
        return f"{obj.handshake_token[:50]}..."
    handshake_token_preview.short_description = 'Handshake Token'
    
    def is_expired_status(self, obj):
        return obj.is_expired()
    is_expired_status.boolean = True
    is_expired_status.short_description = 'Expired'


@admin.register(AccessToken)
class AccessTokenAdmin(admin.ModelAdmin):
    list_display = ['id', 'platform_name', 'token_type', 'expires_at', 'is_expired_status', 'created_at']
    list_filter = ['platform_name', 'created_at']
    search_fields = ['platform_name']
    
    def is_expired_status(self, obj):
        return obj.is_expired()
    is_expired_status.boolean = True
    is_expired_status.short_description = 'Expired'