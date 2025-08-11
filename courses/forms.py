from django import forms
from .models import Course, Lesson, MediaAttachment

class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ["title", "description"]

class CourseFormAdmin(forms.ModelForm):
    class Meta:
        model = Course
        fields = ["title", "description", "teacher"]

class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ["title", "order", "content", "is_published", "video_url"]  # <-- + video_url

class MediaAttachmentForm(forms.ModelForm):
    class Meta:
        model = MediaAttachment
        fields = ["file", "display_name"]
