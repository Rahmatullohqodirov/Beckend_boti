from django.contrib import admin
from .models import VideoCache


@admin.register(VideoCache)
class VideoCacheAdmin(admin.ModelAdmin):
    list_display = ["title", "is_story", "created_at"]
    list_filter = ["is_story"]
    search_fields = ["title", "url"]
    readonly_fields = ["created_at", "updated_at"]
