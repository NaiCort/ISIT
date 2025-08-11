import pytest
from django.urls import reverse

@pytest.mark.django_db
def test_dashboard_requires_login(client):
    url = reverse("courses:teacher_dashboard")
    resp = client.get(url)
    assert resp.status_code == 302  # redirige a login

@pytest.mark.django_db
def test_dashboard_student_forbidden(client, User, password):
    student = User.objects.create_user(username="stu", password=password, role="estudiante")
    client.login(username="stu", password=password)
    url = reverse("courses:teacher_dashboard")
    resp = client.get(url)
    assert resp.status_code == 403

@pytest.mark.django_db
def test_dashboard_docente_ok(client, User, password):
    docente = User.objects.create_user(username="teach", password=password, role="docente", is_staff=True)
    client.login(username="teach", password=password)
    url = reverse("courses:teacher_dashboard")
    resp = client.get(url)
    assert resp.status_code == 200
