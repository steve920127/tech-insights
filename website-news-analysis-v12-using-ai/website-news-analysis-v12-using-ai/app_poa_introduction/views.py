from django.shortcuts import render

def poa_intro_view(request):
    # 這裡可以傳遞一些專案的統計數據給前端展示
    context = {
        'project_version': 'v2.0 (Agentic AI Edition)',
        'data_sources': ['PTT', 'Dcard', '科技新聞', '財報 PDF'],
        'core_techs': ['Django', 'Gemini 1.5', 'LangGraph', 'FAISS', 'BERT']
    }
    return render(request, 'app_poa_introduction/project_intro.html', context)
def frontend_demo_view(request):
    return render(request, 'app_poa_introduction/frontend_demo.html')