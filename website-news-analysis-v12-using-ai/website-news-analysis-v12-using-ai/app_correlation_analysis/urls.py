# app_correlation_analysis/urls.py
from django.urls import path
from . import views

# 宣告命名空間，這必須與總路由的 namespace 完美對接
app_name = 'app_correlation_analysis'

urlpatterns = [
    # 1. 進入關聯分析主網頁的大門
    path('', views.home, name='home'),
    
    # 2. 前端 Ajax 請求皮爾森相關係數與圖表數據的後台接口
    path('api_get_correlation_data/', views.api_get_correlation_data, name='api_get_correlation_data'),
]