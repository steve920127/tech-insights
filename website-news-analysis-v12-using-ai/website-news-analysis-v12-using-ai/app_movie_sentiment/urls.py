from django.urls import path
from . import views

urlpatterns = [
    # 這是你的 HTML 頁面
    path('', views.movie_sentiment_view, name='movie_sentiment'),
    
    # 這是給 Vue 呼叫的 BERT API
    path('api/data/', views.api_movie_sentiment, name='api_movie_sentiment'),
]