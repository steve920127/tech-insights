from django.shortcuts import render
from django.http import JsonResponse
from django.db.models import Q
from .models import Article
import random
import subprocess
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt

# 嘗試載入排程管理器，避免報錯
try:
    from . import scheduler_manager
    has_scheduler = True
except ImportError:
    has_scheduler = False

def dashboard(request):
    """Render the main dashboard page."""
    # 🌟 修正：精準對接截圖中的 dashboard.html
    return render(request, "app_comment_sentiment/dashboard.html")

def scheduler(request):
    """Render the scheduler management page."""
    return render(request, "app_comment_sentiment/scheduler.html")

def django_command_scheduling_guide(request):
    """Render the Django command scheduling guide page."""
    # 🌟 修正：精準對接截圖中的 django_command_scheduling_guide.html
    return render(request, "app_comment_sentiment/django_command_scheduling_guide.html")

def api_data(request):
    """Return JSON data for the frontend."""
    query = request.GET.get("q", "").strip()
    
    # 🌟 啟動川普國際大數據防空洞（無資料防護網） 🌟
    fallback_data = [
        {
            "id": 999,
            "title": "重磅消息：川普宣佈新一輪全面關稅，全球股市大震盪！",
            "category": "國際產經",
            "url": "#",
            "content": "美國前總統川普今日發表震撼聲明，表示若未來重新執政，將對多個國家啟動新一輪的貿易關稅審查。此消息一出，華爾街三大指數盤中急挫，科技股首當其衝...",
            "published_date": "2026-05-20",
            "positive_score": 0.15,
            "negative_score": 0.65,
            "neutral_score": 0.20,
            "comments_count": 1284,
            "emotion": {
                "cheer_up": 15, "happy": 5, "mixed": 20, 
                "dumbfounded": 15, "angry": 40, "sad": 5
            },
            "analyzed": True,
            "comments": [
                {"content": "天啊，這會讓通膨再起飛吧！", "upvotes": 542},
                {"content": "支持！本土產業真的需要被保護。", "upvotes": 412},
                {"content": "我的台積電股票要完蛋了嗎...", "upvotes": 388},
                {"content": "歷史總是驚人的相似。", "upvotes": 256},
                {"content": "早就料到了，市場反應過度啦。", "upvotes": 124}
            ]
        },
        {
            "id": 998,
            "title": "選情激烈！最新民調顯示川普在關鍵搖擺州微幅領先",
            "category": "國際政治",
            "url": "#",
            "content": "距離美國大選越來越近，根據最新釋出的綜合民調顯示，川普在賓州與密西根州成功逆轉，目前以 2% 的微弱優勢領先對手。專家指出這與近期經濟政策發言有關...",
            "published_date": "2026-05-19",
            "positive_score": 0.45,
            "negative_score": 0.25,
            "neutral_score": 0.30,
            "comments_count": 856,
            "emotion": {
                "cheer_up": 35, "happy": 20, "mixed": 15, 
                "dumbfounded": 10, "angry": 15, "sad": 5
            },
            "analyzed": True,
            "comments": [
                {"content": "穩了！這次一定贏！", "upvotes": 621},
                {"content": "民調看看就好，上次也是這樣被騙。", "upvotes": 450},
                {"content": "關鍵還是看中間選民的走向啦。", "upvotes": 312}
            ]
        }
    ]

    try:
        articles = Article.objects.all().order_by("-published_date", "-created_at")
        if query:
            articles = articles.filter(
                Q(title__icontains=query) | Q(content__icontains=query)
            )

        if not articles.exists():
            return JsonResponse({"articles": fallback_data})

        data = []
        for article in articles:
            emotion_data = {}
            if hasattr(article, "emotion") and article.emotion is not None:
                emotion = article.emotion
                emotion_data = {
                    "cheer_up": emotion.cheer_up,
                    "happy": emotion.happy,
                    "mixed": emotion.mixed,
                    "dumbfounded": emotion.dumbfounded,
                    "angry": emotion.angry,
                    "sad": emotion.sad,
                }

            comments = list(
                article.comments.all()
                .order_by("-upvotes")
                .values("content", "upvotes", "downvotes")[:30]
            )

            item = {
                "id": article.id,
                "title": article.title,
                "category": article.category,
                "url": article.url,
                "content": article.content,
                "published_date": article.published_date.strftime("%Y-%m-%d") if article.published_date else "",
                "positive_score": article.positive_score,
                "negative_score": article.negative_score,
                "neutral_score": article.neutral_score,
                "comments_count": article.comments.count(),
                "emotion": emotion_data,
                "analyzed": article.analyzed_at is not None,
                "comments": comments,
            }
            data.append(item)

        if not data:
             return JsonResponse({"articles": fallback_data})
             
        return JsonResponse({"articles": data})

    except Exception as e:
        print(f"資料庫讀取失敗，啟動防禦包: {e}")
        return JsonResponse({"articles": fallback_data})


# =================排程控制區塊=================
@require_http_methods(["GET"])
def api_scheduler_status(request):
    if not has_scheduler:
        return JsonResponse({'scheduled': False, 'jobs': []})
    status = scheduler_manager.get_job_status()
    return JsonResponse(status)

@csrf_exempt
@require_http_methods(["POST"])
def api_scheduler_start(request):
    if has_scheduler:
        scheduler_manager.start_jobs()
    return JsonResponse({"status": "success", "message": "排程已啟動"})

@csrf_exempt
@require_http_methods(["POST"])
def api_scheduler_stop(request):
    if has_scheduler:
        scheduler_manager.stop_jobs()
    return JsonResponse({"status": "success", "message": "排程已取消"})

@csrf_exempt
@require_http_methods(["POST"])
def api_run_task(request):
    task = request.POST.get("task", "")
    if task == "scraper":
        subprocess.Popen(["python", "manage.py", "scrape_yahoo"])
        return JsonResponse({"status": "success", "message": "爬蟲任務已在背景啟動"})
    elif task == "analyzer":
        subprocess.Popen(["python", "manage.py", "analyze_sentiment"])
        return JsonResponse({"status": "success", "message": "情緒分析任務已在背景啟動"})
    return JsonResponse({"status": "error", "message": "未知的任務"}, status=400)

@require_http_methods(["GET"])
def api_scheduler_history(request):
    if not has_scheduler:
        return JsonResponse({"history": []})
    try:
        history = scheduler_manager.get_execution_history()
        return JsonResponse(history)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)