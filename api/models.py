from django.db import models


class VideoCache(models.Model):
    url = models.URLField(unique=True, max_length=2000)
    title = models.CharField(max_length=500)
    thumbnail = models.URLField(max_length=2000, blank=True, null=True)
    description = models.TextField(blank=True, default="")  # ✅ hashtag uchun
    mp4_formats = models.JSONField(default=list)
    m3u8_formats = models.JSONField(default=list)
    is_story = models.BooleanField(default=False)
    story_file = models.FileField(upload_to="stories/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title or self.url