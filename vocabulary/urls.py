from django.urls import path
from . import views

urlpatterns = [
    path('add/', views.add_words_view, name='add_words'),
    path('list/', views.word_list_view, name='word_list'),
    path('delete/<int:word_id>/', views.delete_word_view, name='delete_word'),
]