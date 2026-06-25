# app_taipei_mayor/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # 這裡保持空字串，它就會乖乖接在總路由的 global_pk/ 後面
    path('', views.json_mayor_page, name='global_pk_home'),
    
    # 前端 Ajax 請求資料的相對路徑
    path('api_get_taipei_mayor_data/', views.api_get_taipei_mayor_data, name='api_get_taipei_mayor_data'),
]