import re
import uuid
import yt_dlp
from pathlib import Path
from django.conf import settings


def detect_url_type(url: str) -> str:
    url = url.strip()
    if re.search(r'(?:https?://)?(?:www\.)?(?:youtube\.com/(?:watch|shorts|embed|v)|youtu\.be/)', url):
        return "youtube"
    if re.search(r'(?:https?://)?(?:www\.)?instagram\.com/(?:stories/|[a-zA-Z0-9_.]+/stories/)', url):
        return "instagram_story"
    if re.search(r'(?:https?://)?(?:www\.)?instagram\.com/(?:p|reel|tv)/', url):
        return "instagram"
    return "unknown"


def _make_cookies_file() -> str | None:
    sessionid = getattr(settings, "INSTAGRAM_SESSIONID", "")
    if not sessionid:
        return None
    cookies_path = Path(settings.BASE_DIR) / "ig_session_cookies.txt"
    lines = [
        "# Netscape HTTP Cookie File",
        "",
        "\t".join([".instagram.com", "TRUE", "/", "TRUE", "2999999999", "sessionid", sessionid]),
        "\t".join([".instagram.com", "TRUE", "/", "TRUE", "2999999999", "ds_user_id", "0"]),
    ]
    cookies_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(cookies_path)


def _ydl_opts(extra: dict = None) -> dict:
    opts = {
        "quiet": True,
        "no_warnings": True,
        "nocheckcertificate": True,
        "skip_download": True,
        "socket_timeout": 30,
        "retries": 3,
        "fragment_retries": 3,
        "concurrent_fragment_downloads": 8,
    }
    cookies_file = _make_cookies_file()
    if cookies_file:
        opts["cookiefile"] = cookies_file
    if extra:
        opts.update(extra)
    return opts


def get_video_info(url: str) -> dict:
    url_type = detect_url_type(url)

    try:
        with yt_dlp.YoutubeDL(_ydl_opts()) as ydl:
            info = ydl.extract_info(url, download=False)

        print("TITLE:", info.get("title"))
        print("FORMATS COUNT:", len(info.get("formats", [])))

    except Exception as e:
        print("ERROR:", e)
        return {"error": str(e)}

    return _parse_ydl_info(info, is_story=(url_type == "instagram_story"))


def _parse_ydl_info(info: dict, is_story: bool) -> dict:
    title = info.get("title") or "Noma'lum"
    thumbnail = info.get("thumbnail") or ""
    description = info.get("description") or ""
    formats = info.get("formats") or []

    mp4_list = []
    m3u8_list = []

    best_audio = None

    for f in formats:
        if (
            f.get("acodec", "none") != "none"
            and f.get("vcodec", "none") == "none"
            and f.get("url")
        ):
            if not best_audio or (f.get("abr") or 0) > (best_audio.get("abr") or 0):
                best_audio = f

    video_formats = []

    for f in formats:
        if not f.get("url"):
            continue

        if f.get("vcodec", "none") == "none":
            continue

        height = f.get("height") or 0

        video_formats.append({
            "height": height,
            "url": f.get("url"),
            "filesize": f.get("filesize") or f.get("filesize_approx"),
            "has_audio": f.get("acodec", "none") != "none",
        })

    video_formats.sort(key=lambda x: x["height"], reverse=True)

    seen = set()

    for f in video_formats:
        h = f["height"]

        if h in seen:
            continue

        seen.add(h)

        mp4_list.append({
            "quality": f"{h}p" if h else "Auto",
            "label": f"MP4 {h}p" if h else "MP4 Auto",
            "url": f["url"],
            "filesize": f["filesize"],
            "audio_url": None if f["has_audio"] else (
                best_audio["url"] if best_audio else None
            ),
        })

        if len(mp4_list) >= 6:
            break

    for f in formats:
        if (
            f.get("protocol") in ("m3u8", "m3u8_native")
            and f.get("url")
        ):
            h = f.get("height") or 0

            m3u8_list.append({
                "quality": f"{h}p" if h else "Auto",
                "label": f"M3U8 {h}p" if h else "M3U8 Auto",
                "url": f["url"],
            })

    print("TITLE:", title)
    print("FORMATS:", len(formats))
    print("MP4:", len(mp4_list))
    print("M3U8:", len(m3u8_list))

    return {
        "title": title,
        "thumbnail": thumbnail,
        "description": description,
        "mp4_formats": mp4_list,
        "m3u8_formats": m3u8_list,
        "is_story": is_story,
    }



def download_story(url: str):
    stories_dir = settings.STORIES_DIR
    filename = f"{uuid.uuid4()}.mp4"
    filepath = stories_dir / filename
    opts = _ydl_opts({
        "skip_download": False,
        "outtmpl": str(filepath),
        "format": "best[ext=mp4]/best",
    })
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([url])
        if filepath.exists():
            return f"stories/{filename}"
    except Exception as e:
        print(f"Story yuklashda xatolik: {e}")
    return None


def search_videos(query: str, max_results: int = 5) -> list:
    opts = {
        "quiet": True,
        "no_warnings": True,
        "nocheckcertificate": True,
        "skip_download": True,
        "default_search": "ytsearch",
        "extract_flat": "in_playlist",
    }
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(f"ytsearch{max_results}:{query}", download=False)
    except Exception as e:
        print(f"Search xatosi: {e}")
        return []

    results = []
    for entry in info.get("entries", []) or []:
        if entry:
            video_id = entry.get("id")
            url = entry.get("url") or entry.get("webpage_url")
            if video_id and not url:
                url = f"https://www.youtube.com/watch?v={video_id}"
            results.append({
                "title": entry.get("title", "Noma'lum"),
                "url": url,
                "thumbnail": entry.get("thumbnail", ""),
                "duration": entry.get("duration"),
                "uploader": entry.get("uploader", ""),
            })
    return results

# def download_video(url: str) -> str | None:
#     if not url:
#         return None
#
#     videos_dir = Path(settings.BASE_DIR) / "media" / "videos"
#     videos_dir.mkdir(parents=True, exist_ok=True)
#
#     filename = f"{uuid.uuid4()}.mp4"
#     filepath = videos_dir / filename
#
#     ydl_opts = {
#         "outtmpl": str(filepath),
#         "format": "bestvideo+bestaudio/best",
#         "merge_output_format": "mp4",
#         "quiet": False,
#         "no_warnings": False,
#         "noplaylist": True,
#         "prefer_ffmpeg": True,
#         "nocheckcertificate": True,
#     }
#
#     try:
#         with yt_dlp.YoutubeDL(ydl_opts) as ydl:
#             ydl.download([url])
#
#         if filepath.exists():
#             print("Downloaded:", filepath)
#             return str(filepath)
#
#     except Exception as e:
#         print("DOWNLOAD ERROR:", e)
#
#     return None


def download_video(url: str) -> str | None:
    if not url:
        print("URL bo'sh")
        return None

    print("DOWNLOAD START:", url)

    videos_dir = Path(settings.MEDIA_ROOT) / "videos"
    videos_dir.mkdir(parents=True, exist_ok=True)

    filename = f"{uuid.uuid4()}.mp4"
    filepath = videos_dir / filename

    cookies_file = _make_cookies_file()

    ydl_opts = {
        "outtmpl": str(filepath),

        # 🔥 BEST FORMAT (YouTube + Instagram)
        "format": "bv*+ba/b",
        "merge_output_format": "mp4",

        "noplaylist": True,
        "geo_bypass": True,

        "quiet": False,
        "no_warnings": False,

        "retries": 10,
        "fragment_retries": 10,
        "socket_timeout": 30,

        "prefer_ffmpeg": True,
        "nocheckcertificate": True,
        "ignoreerrors": False,
    }

    if cookies_file:
        ydl_opts["cookiefile"] = cookies_file

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

    except Exception as e:
        print("DOWNLOAD ERROR:", str(e))
        return None

    if not filepath.exists() or filepath.stat().st_size == 0:
        print("FILE NOT CREATED OR EMPTY")
        return None

    print("DOWNLOADED OK:", filepath)

    # 🔥 DB SAVE (FIXED FOR YOUR MODEL)
    try:
        from .models import VideoCache
        from django.core.files import File

        with open(filepath, "rb") as f:
            obj = VideoCache.objects.create(
                url=url,
                title="",
                thumbnail="",
                description="",
                mp4_formats=[],
                m3u8_formats=[],
                is_story=False,
            )

            obj.story_file.save(filename, File(f))
            obj.save()

        print("DB SAVED OK")

    except Exception as e:
        print("DB SAVE ERROR:", str(e))

    return str(filepath)