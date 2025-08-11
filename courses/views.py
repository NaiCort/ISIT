from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from .models import Course, Lesson, Enrollment, MediaAttachment
from .forms import CourseForm, CourseFormAdmin, LessonForm, MediaAttachmentForm
from .utils import get_embed_url
from accounts.decorators import teacher_or_admin_required
from learning.models import LessonProgress

# ---------- Vistas públicas (ya las tenías) ----------
def catalog(request):
    courses = Course.objects.select_related('teacher').order_by('-created_at')
    return render(request, 'courses/catalog.html', {'courses': courses})

def course_detail(request, slug):
    course = get_object_or_404(
        Course.objects.select_related('teacher').prefetch_related('lessons'),
        slug=slug
    )
    user_enrollment = None
    completed_ids = set()
    if request.user.is_authenticated:
        user_enrollment = Enrollment.objects.filter(course=course, student=request.user).first()
        if user_enrollment:
            completed_ids = set(
                LessonProgress.objects.filter(
                    student=request.user, lesson__course=course, is_completed=True
                ).values_list('lesson_id', flat=True)
            )
    return render(request, 'courses/course_detail.html', {
        'course': course,
        'user_enrollment': user_enrollment,
        'completed_ids': completed_ids,
    })

@login_required
def enroll(request, slug):
    course = get_object_or_404(Course, slug=slug)
    enrollment, created = Enrollment.objects.get_or_create(course=course, student=request.user)
    if created:
        messages.success(request, f"Te inscribiste a {course.title}.")
    else:
        messages.info(request, f"Ya estabas inscrito en {course.title}.")
    return redirect('courses:my_courses')

@login_required
def my_courses(request):
    enrolls = (Enrollment.objects
               .select_related('course')
               .filter(student=request.user)
               .order_by('-created_at'))
    return render(request, 'courses/my_courses.html', {'enrollments': enrolls})

# ---------- Helpers de permiso de autor ----------
def _require_owner_or_admin(request, course):
    user = request.user
    if user.is_superuser:
        return
    is_adm = getattr(user, "is_admin", lambda: False)()
    if is_adm:
        return
    # Si es docente, debe ser el dueño del curso
    is_doc = getattr(user, "is_docente", lambda: False)()
    if is_doc and course.teacher_id == user.id:
        return
    raise PermissionDenied("No puedes modificar este curso.")

# --- NUEVO: página pública de lección --------------------------------------
def lesson_view(request, course_slug, lesson_id):
    course = get_object_or_404(Course, slug=course_slug)
    lesson = get_object_or_404(
        Lesson.objects.prefetch_related('attachments'),
        id=lesson_id, course=course, is_published=True
    )
    embed = get_embed_url(lesson.video_url) if lesson.video_url else None

    # Progreso del usuario en esta lección (si está inscrito)
    user_enrollment = None
    is_completed = False
    if request.user.is_authenticated:
        user_enrollment = Enrollment.objects.filter(course=course, student=request.user).first()
        if user_enrollment:
            from learning.models import LessonProgress
            is_completed = LessonProgress.objects.filter(
                student=request.user, lesson=lesson, is_completed=True
            ).exists()

    return render(request, 'courses/lesson_detail.html', {
        'course': course,
        'lesson': lesson,
        'embed_url': embed,
        'user_enrollment': user_enrollment,
        'is_completed': is_completed,
    })

# --- NUEVO: subir y borrar adjuntos (panel docente) ------------------------
@teacher_or_admin_required
def attachment_add(request, course_slug, lesson_id):
    course = get_object_or_404(Course, slug=course_slug)
    _require_owner_or_admin(request, course)
    lesson = get_object_or_404(Lesson, id=lesson_id, course=course)

    if request.method == "POST":
        form = MediaAttachmentForm(request.POST, request.FILES)
        if form.is_valid():
            att = form.save(commit=False)
            att.lesson = lesson
            att.save()
            messages.success(request, "Adjunto subido.")
            return redirect('courses:lesson_edit', course_slug=course.slug, lesson_id=lesson.id)
    else:
        form = MediaAttachmentForm()

    return render(request, 'courses/teacher/attachment_form.html', {
        'form': form,
        'course': course,
        'lesson': lesson
    })
    
@teacher_or_admin_required
def attachment_delete(request, course_slug, lesson_id, att_id):
    course = get_object_or_404(Course, slug=course_slug)
    _require_owner_or_admin(request, course)
    lesson = get_object_or_404(Lesson, id=lesson_id, course=course)
    att = get_object_or_404(MediaAttachment, id=att_id, lesson=lesson)

    if request.method == "POST":
        att.delete()
        messages.success(request, "Adjunto eliminado.")
        return redirect('courses:lesson_edit', course_slug=course.slug, lesson_id=lesson.id)

    return render(request, 'courses/teacher/attachment_confirm_delete.html', {
        'course': course, 'lesson': lesson, 'att': att
    })

# ---------- Panel docente ----------
@teacher_or_admin_required
def teacher_dashboard(request):
    user = request.user
    if user.is_superuser or getattr(user, "is_admin", lambda: False)():
        courses = Course.objects.select_related('teacher').order_by('-created_at')
    else:
        courses = Course.objects.filter(teacher=user).select_related('teacher').order_by('-created_at')
    return render(request, 'courses/teacher/dashboard.html', {'courses': courses})

@teacher_or_admin_required
def course_create(request):
    user = request.user
    is_admin = user.is_superuser or getattr(user, "is_admin", lambda: False)()
    FormClass = CourseFormAdmin if is_admin else CourseForm

    if request.method == "POST":
        form = FormClass(request.POST)
        if form.is_valid():
            course = form.save(commit=False)
            if not is_admin:
                course.teacher = user  # Docente crea para sí mismo
            course.save()
            messages.success(request, "Curso creado correctamente.")
            return redirect('courses:teacher_dashboard')
    else:
        form = FormClass()
    return render(request, 'courses/teacher/course_form.html', {'form': form, 'mode': 'create'})

@teacher_or_admin_required
def course_edit(request, slug):
    course = get_object_or_404(Course, slug=slug)
    _require_owner_or_admin(request, course)

    user = request.user
    is_admin = user.is_superuser or getattr(user, "is_admin", lambda: False)()
    FormClass = CourseFormAdmin if is_admin else CourseForm

    if request.method == "POST":
        form = FormClass(request.POST, instance=course)
        if form.is_valid():
            course = form.save(commit=False)
            if not is_admin:
                course.teacher = user  # no permitir cambiar de owner si no es admin
            course.save()
            messages.success(request, "Curso actualizado.")
            return redirect('courses:teacher_dashboard')
    else:
        form = FormClass(instance=course)
    return render(request, 'courses/teacher/course_form.html', {'form': form, 'mode': 'edit', 'course': course})

@teacher_or_admin_required
def course_delete(request, slug):
    course = get_object_or_404(Course, slug=slug)
    _require_owner_or_admin(request, course)

    if request.method == "POST":
        title = course.title
        course.delete()
        messages.success(request, f"Curso “{title}” eliminado.")
        return redirect('courses:teacher_dashboard')
    return render(request, 'courses/teacher/course_confirm_delete.html', {'course': course})

@teacher_or_admin_required
def lesson_create(request, course_slug):
    course = get_object_or_404(Course, slug=course_slug)
    _require_owner_or_admin(request, course)

    if request.method == "POST":
        form = LessonForm(request.POST)
        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.course = course
            lesson.save()
            messages.success(request, "Lección creada.")
            return redirect('courses:course_edit', slug=course.slug)
    else:
        form = LessonForm()
    return render(request, 'courses/teacher/lesson_form.html', {'form': form, 'course': course, 'mode': 'create'})

@teacher_or_admin_required
def lesson_edit(request, course_slug, lesson_id):
    course = get_object_or_404(Course, slug=course_slug)
    _require_owner_or_admin(request, course)
    lesson = get_object_or_404(Lesson, id=lesson_id, course=course)

    if request.method == "POST":
        form = LessonForm(request.POST, instance=lesson)
        if form.is_valid():
            form.save()
            messages.success(request, "Lección actualizada.")
            return redirect('courses:course_edit', slug=course.slug)
    else:
        form = LessonForm(instance=lesson)
    return render(request, 'courses/teacher/lesson_form.html', {'form': form, 'course': course, 'mode': 'edit', 'lesson': lesson})

@teacher_or_admin_required
def lesson_delete(request, course_slug, lesson_id):
    course = get_object_or_404(Course, slug=course_slug)
    _require_owner_or_admin(request, course)
    lesson = get_object_or_404(Lesson, id=lesson_id, course=course)

    if request.method == "POST":
        title = lesson.title
        lesson.delete()
        messages.success(request, f"Lección “{title}” eliminada.")
        return redirect('courses:course_edit', slug=course.slug)
    return render(request, 'courses/teacher/lesson_confirm_delete.html', {'course': course, 'lesson': lesson})
