from django.urls import path
from . import views

app_name = 'app_user_keyword_db'

urlpatterns = [
    path('', views.home, name='home'),
    # 🌟 精準對接前端 Ajax 呼叫的名稱
    path('api_get_userkey_data/', views.api_get_userkey_data, name='api_get_userkey_data'),
]