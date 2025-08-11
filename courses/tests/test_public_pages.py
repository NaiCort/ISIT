import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from courses.models import Course

User = get_user_model()

@pytest.mark.django_db
def test_catalog_and_course_detail(client):
    teacher = User.objects.create_user(username="t2", password="x", role="docente")
    c = Course.objects.create(title="Algo", description="desc", teacher=teacher)
    resp = client.get(reverse("courses:catalog"))
    assert resp.status_code == 200
    resp = client.get(c.get_absolute_url())
    assert resp.status_code == 200
