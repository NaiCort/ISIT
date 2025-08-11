from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from courses.models import Lesson, Enrollment
from courses.utils import recalc_progress
from .models import LessonProgress

@login_required
def mark_done(request, lesson_id):
    lesson = get_object_or_404(Lesson, id=lesson_id, is_published=True)
    enrollment = Enrollment.objects.filter(course=lesson.course, student=request.user).first()
    if not enrollment:
        messages.warning(request, "Debes inscribirte en el curso para marcar progreso.")
        return redirect(lesson.course.get_absolute_url())

    lp, _ = LessonProgress.objects.get_or_create(student=request.user, lesson=lesson)
    if not lp.is_completed:
        lp.is_completed = True
        lp.completed_at = timezone.now()
        lp.save(update_fields=['is_completed', 'completed_at'])

    recalc_progress(enrollment)
    messages.success(request, f"Lección “{lesson.title}” marcada como completada.")
    return redirect(lesson.course.get_absolute_url())

@login_required
def mark_undone(request, lesson_id):
    lesson = get_object_or_404(Lesson, id=lesson_id)
    enrollment = Enrollment.objects.filter(course=lesson.course, student=request.user).first()
    if not enrollment:
        messages.warning(request, "No estás inscrito en el curso.")
        return redirect(lesson.course.get_absolute_url())

    lp = LessonProgress.objects.filter(student=request.user, lesson=lesson).first()
    if lp and lp.is_completed:
        lp.is_completed = False
        lp.completed_at = None
        lp.save(update_fields=['is_completed', 'completed_at'])

    recalc_progress(enrollment)
    messages.info(request, f"Lección “{lesson.title}” desmarcada.")
    return redirect(lesson.course.get_absolute_url())
