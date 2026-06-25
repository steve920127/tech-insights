from django.urls import path
from . import views

urlpatterns = [
    path('', views.llm_report_view, name='userkeyword_llm_report'),
]