from django.contrib import admin
from django.urls import path, include

# 🌟 引入專案總覽的視圖，準備將它設為首頁 🌟
from app_poa_introduction import views as poa_views

urlpatterns = [
    # ==========================================
    # 🌟 網站大門首頁 (Home) 🌟
    # ==========================================
    path('', poa_views.poa_intro_view, name='home'),
    
    # 專案總覽模組本身的路由 (保留，讓 /poa_intro/frontend_demo/ 等功能正常運作)
    path('poa_intro/', include('app_poa_introduction.urls')),

    # ==========================================
    # 1. 基礎熱門與檢索分析
    # ==========================================
    path('topword/', include('app_top_keyword.urls')),
    path('topperson/', include('app_top_person.urls')),
    path('topner/', include('app_top_ner.urls')),
    path('userkeyword/', include('app_user_keyword.urls')),
    path('userkeyword_assoc/', include('app_user_keyword_association.urls')),
    
    # ==========================================
    # 2. 資料庫與趨勢分析
    # ==========================================
    path('userkeyword_db/', include('app_user_keyword_db.urls')),
    path('topperson_sa/', include('app_top_person_sqlalchemy_db.urls')),
    path('correlation/', include('app_correlation_analysis.urls')),
    
    # ==========================================
    # 3. 專題觀測 (市長、特定人物)
    # ==========================================
    path('global_pk/', include('app_taipei_mayor.urls')),
    path('scchen/', include('app_scchen.urls')),  # 將原本的首頁改到這裡，保留原本的功能
    
    # ==========================================
    # 4. 深度學習與情緒分析 (DL)
    # ==========================================
    path('userkeyword_senti/', include('app_user_keyword_sentiment.urls')),
    path('comment_sentiment/', include('app_comment_sentiment.urls')),
    path('movie_sentiment/', include('app_movie_sentiment.urls')),
    
    # ==========================================
    # 5. Agentic AI 與 RAG 知識庫引擎
    # ==========================================
    path('userkeyword_llm/', include('app_user_keyword_llm_report.urls')),
    path('agent_genaisdk/', include('app_agent_genaisdk.urls')),
    path('agent_langchain/', include('app_agent_langchain.urls')),
    path('agent_langgraph/', include('app_agent_langgraph.urls')),
    path('rag_basic/', include('app_rag_basic.urls')),
    path('rag_agent/', include('app_rag_agent.urls')),
    path('course_intro/', include('app_course_intro.urls')),
]