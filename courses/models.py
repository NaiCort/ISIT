from django.db import models
from django.utils.text import slugify
from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.core.exceptions import ValidationError


class Course(models.Model):
    title = models.CharField(max_length=180)
    description = models.TextField()
    slug = models.SlugField(unique=True, blank=True)
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='courses',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse("courses:course_detail", kwargs={"slug": self.slug})

    def __str__(self):
        return self.title


class Lesson(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='lessons')
    title = models.CharField(max_length=180)
    order = models.PositiveIntegerField(default=1)
    content = models.TextField(blank=True)
    is_published = models.BooleanField(default=True)
    # nuevo para multimedia
    video_url = models.URLField(blank=True)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f"{self.course.title} — {self.title}"


# -------- Adjuntos ----------------------------------------------------------

def validate_file_size_15mb(f):
    if f.size > 15 * 1024 * 1024:
        raise ValidationError("El archivo supera 15 MB.")

def attachment_upload_path(instance, filename):
    # media/lessons/<lesson_id>/<filename>
    return f"lessons/{instance.lesson_id}/{filename}"

class MediaAttachment(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField(
        upload_to=attachment_upload_path,
        validators=[
            FileExtensionValidator(allowed_extensions=[
                'pdf','png','jpg','jpeg','gif','webp','zip','rar','7z','doc','docx',
                'ppt','pptx','xls','xlsx','txt'
            ]),
            validate_file_size_15mb
        ]
    )
    display_name = models.CharField("Nombre a mostrar", max_length=200, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.display_name or self.file.name


class Enrollment(models.Model):
    STATUS_CHOICES = (
        ('activo', 'Activo'),
        ('completado', 'Completado'),
    )

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='enrollments')
    status = models.CharField(max_length=12, choices=STATUS_CHOICES, default='activo')
    progress_pct = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('course', 'student')

    def __str__(self):
        return f"{self.student.username} → {self.course.title} ({self.status} - {self.progress_pct}%)"
