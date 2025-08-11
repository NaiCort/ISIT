from django.urls import path
from . import views

app_name = 'courses'

urlpatterns = [
    # Públicas:
    path('curso/<slug:course_slug>/leccion/<int:lesson_id>/', views.lesson_view, name='lesson_view'),
    path('', views.catalog, name='catalog'),
    path('curso/<slug:slug>/', views.course_detail, name='course_detail'),
    path('inscribirse/<slug:slug>/', views.enroll, name='enroll'),
    path('mis-cursos/', views.my_courses, name='my_courses'),

    # Docente (adjuntos):
    path('docente/curso/<slug:course_slug>/leccion/<int:lesson_id>/adjunto/nuevo/', views.attachment_add, name='attachment_add'),
    path('docente/curso/<slug:course_slug>/leccion/<int:lesson_id>/adjunto/<int:att_id>/eliminar/', views.attachment_delete, name='attachment_delete'),

    path('docente/', views.teacher_dashboard, name='teacher_dashboard'),
    path('docente/curso/nuevo/', views.course_create, name='course_create'),
    path('docente/curso/<slug:slug>/editar/', views.course_edit, name='course_edit'),
    path('docente/curso/<slug:slug>/eliminar/', views.course_delete, name='course_delete'),

    path('docente/curso/<slug:course_slug>/leccion/nueva/', views.lesson_create, name='lesson_create'),
    path('docente/curso/<slug:course_slug>/leccion/<int:lesson_id>/editar/', views.lesson_edit, name='lesson_edit'),
    path('docente/curso/<slug:course_slug>/leccion/<int:lesson_id>/eliminar/', views.lesson_delete, name='lesson_delete'),
]
