from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .services import get_video_info, download_story, detect_url_type, search_videos


class CheckView(APIView):

    def post(self, request):
        url = request.data.get("url", "").strip()

        if not url:
            return Response({"error": "url maydoni bo'sh"}, status=status.HTTP_400_BAD_REQUEST)

        url_type = detect_url_type(url)
        if url_type == "unknown":
            return Response(
                {"error": "Faqat YouTube va Instagram qo'llab-quvvatlanadi."},
                status=status.HTTP_400_BAD_REQUEST
            )

        if url_type == "instagram_story":
            info = get_video_info(url)
            if not info or info.get("error"):
                return Response(
                    {"error": info.get("error", "Story info topilmadi")},
                    status=status.HTTP_502_BAD_GATEWAY
                )
            story_file = download_story(url)
            story_file_path = None
            if story_file:
                story_file_path = str(settings.MEDIA_ROOT / story_file)
            return Response({
                "title": info.get("title", ""),
                "thumbnail": info.get("thumbnail") or "",
                "description": info.get("description", ""),
                "is_story": True,
                "story_file_url": None,
                "story_file_path": story_file_path,
                "mp4_formats": [],
                "m3u8_formats": [],
            })

        # Cache yo'q — har safar yangi ma'lumot
        info = get_video_info(url)
        if not info or info.get("error"):
            return Response(
                {"error": info.get("error", "Video info topilmadi")},
                status=status.HTTP_502_BAD_GATEWAY
            )

        return Response({
            "title": info.get("title", ""),
            "thumbnail": info.get("thumbnail") or "",
            "description": info.get("description", ""),
            "is_story": False,
            "story_file_url": None,
            "story_file_path": None,
            "mp4_formats": info.get("mp4_formats", []),
            "m3u8_formats": info.get("m3u8_formats", []),
        })


class SearchView(APIView):
    def post(self, request):
        query = request.data.get("query", "").strip()
        if not query:
            return Response({"error": "query bo'sh"}, status=status.HTTP_400_BAD_REQUEST)
        results = search_videos(query, max_results=5)
        return Response({"results": results})