from django.contrib import admin

from .models import StreamParticipant, StreamSession


@admin.register(StreamSession)
class StreamSessionAdmin(admin.ModelAdmin):
    list_display = ("code", "video", "host", "is_active", "created_at")
    list_filter = ("is_active",)
    list_select_related = ("video", "host")


@admin.register(StreamParticipant)
class StreamParticipantAdmin(admin.ModelAdmin):
    list_display = ("user", "stream", "role", "joined_at")
    list_select_related = ("user", "stream")
