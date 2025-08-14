from django.urls import path
from . import views

app_name = 'tours'

urlpatterns = [
    # Кастомная страница редактирования программы тура
    path('program/<int:tour_id>/', views.edit_tour_program, name='edit_program'),
    path('activity/add/', views.AddActivityView.as_view(), name='add_activity'),
]
