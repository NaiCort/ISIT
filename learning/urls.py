from django.urls import path
from . import views

app_name = 'learning'

urlpatterns = [
    path('done/<int:lesson_id>/', views.mark_done, name='mark_done'),
    path('undone/<int:lesson_id>/', views.mark_undone, name='mark_undone'),
]
