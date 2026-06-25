# app_user_keyword_sentiment/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # 只要有人進來，就直接把 home 畫面渲染出去！
    path('', views.home, name='home'),
    path('api_get_userkey_sentiment/', views.api_get_userkey_sentiment, name='api_get_userkey_sentiment'),
]