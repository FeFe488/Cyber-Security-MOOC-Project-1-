
from django.urls import path
from . import views

urlpatterns = [
    path('', views.unsafe_login, name='login'),
    path('secret/', views.secret_notes, name='secret'),
    path('note/<int:note_id>/', views.view_note, name='view_note'),
    path('add/', views.add_note, name='add_note'),
]