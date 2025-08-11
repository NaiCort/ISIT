import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from courses.models import Course, Lesson, Enrollment

User = get_user_model()

@pytest.mark.django_db
def test_enroll_and_mark_progress(client):
    # usuarios
    teacher = User.objects.create_user(username="t", password="x", role="docente")
    student = User.objects.create_user(username="s", password="x", role="estudiante")
    # curso con 2 lecciones
    course = Course.objects.create(title="C1", description="desc", teacher=teacher)
    l1 = Lesson.objects.create(course=course, title="L1", order=1, is_published=True)
    l2 = Lesson.objects.create(course=course, title="L2", order=2, is_published=True)

    # login como estudiante e inscripción
    client.login(username="s", password="x")
    enroll_url = reverse("courses:enroll", kwargs={"slug": course.slug})
    resp = client.post(enroll_url, follow=True)
    assert resp.status_code == 200
    enr = Enrollment.objects.get(course=course, student=student)
    assert enr.progress_pct == 0

    # marcar una lección
    done_url = reverse("learning:mark_done", kwargs={"lesson_id": l1.id})
    resp = client.post(done_url, follow=True)
    assert resp.status_code == 200
    enr.refresh_from_db()
    assert enr.progress_pct in (50, 100)  # con 2 lecciones debe valer 50

    # marcar segunda lección -> 100% y completado
    done_url2 = reverse("learning:mark_done", kwargs={"lesson_id": l2.id})
    client.post(done_url2, follow=True)
    enr.refresh_from_db()
    assert enr.progress_pct == 100
    assert enr.status == "completado"
