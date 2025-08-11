from courses.utils import get_embed_url

def test_get_embed_url_youtube_watch():
    url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    assert get_embed_url(url) == "https://www.youtube.com/embed/dQw4w9WgXcQ"

def test_get_embed_url_youtube_short():
    url = "https://youtu.be/dQw4w9WgXcQ"
    assert get_embed_url(url) == "https://www.youtube.com/embed/dQw4w9WgXcQ"

def test_get_embed_url_vimeo():
    url = "https://vimeo.com/123456789"
    assert get_embed_url(url) == "https://player.vimeo.com/video/123456789"

def test_get_embed_url_unknown():
    assert get_embed_url("https://ejemplo.com/video.mp4") is None
