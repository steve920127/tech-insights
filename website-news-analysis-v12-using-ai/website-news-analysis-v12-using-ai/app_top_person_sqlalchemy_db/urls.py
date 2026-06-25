# app_top_person_sqlalchemy_db/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # 這才是 SQLAlchemy 排行榜原本該有的通道
    path('', views.home, name='home'),
    path('api_get_topPerson_sqlalchemy/', views.api_get_topPerson, name='api_get_topPerson_sqlalchemy'),
]