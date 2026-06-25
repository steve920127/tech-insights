from django.urls import path
from . import views

urlpatterns = [
    # 原本的專案總覽頁面 (對應 http://127.0.0.1:8000/poa_intro/)
    path('', views.poa_intro_view, name='poa_intro'),
    
    # 🌟 新增：前端框架展示頁面 (對應 http://127.0.0.1:8000/poa_intro/frontend_demo/) 🌟
    path('frontend_demo/', views.frontend_demo_view, name='frontend_demo'),
]