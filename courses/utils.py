from courses.models import Lesson, Enrollment
from learning.models import LessonProgress

def recalc_progress(enrollment: Enrollment) -> None:
    course = enrollment.course
    student = enrollment.student

    total = Lesson.objects.filter(course=course, is_published=True).count()
    if total == 0:
        enrollment.progress_pct = 0
        enrollment.status = 'activo'
        enrollment.save(update_fields=['progress_pct', 'status'])
        return

    completed = LessonProgress.objects.filter(
        student=student, lesson__course=course,
        lesson__is_published=True, is_completed=True
    ).count()

    pct = round((completed * 100) / total)
    enrollment.progress_pct = pct
    enrollment.status = 'completado' if pct >= 100 else 'activo'
    enrollment.save(update_fields=['progress_pct', 'status'])

import re

def get_embed_url(url: str) -> str | None:
    if not url:
        return None

    # YouTube: https://www.youtube.com/watch?v=ID  |  https://youtu.be/ID
    yt1 = re.search(r'(?:v=|youtu\.be/)([\w\-]{6,})', url)
    if yt1:
        return f"https://www.youtube.com/embed/{yt1.group(1)}"

    # Vimeo: https://vimeo.com/123456789
    vm = re.search(r'vimeo\.com/(\d+)', url)
    if vm:
        return f"https://player.vimeo.com/video/{vm.group(1)}"

    # URL no reconocida -> None (se mostrará como enlace normal)
    return None
