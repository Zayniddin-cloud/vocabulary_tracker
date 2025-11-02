from django.urls import path
from . import views

urlpatterns = [
    path('check/', views.test_check_view, name='test_check'),
    path('take/<int:test_id>/', views.take_test_view, name='take_test'),
    path('result/<int:test_id>/', views.test_result_view, name='test_result'),
]