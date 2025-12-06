from django.urls import path
from . import views

urlpatterns = [
    # 메인 페이지 (http://127.0.0.1:8000/)
    path('', views.index, name='index'),
]