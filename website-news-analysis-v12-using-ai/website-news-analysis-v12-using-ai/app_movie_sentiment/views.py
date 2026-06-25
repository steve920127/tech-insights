import json
import hashlib
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

# 🌟 匯入 Hugging Face 深度學習模型庫
from transformers import pipeline

# ==========================================
# 🤖 初始化全域 BERT 模型 (啟動時僅載入一次，避免重複下載)
# ==========================================
print("=====================================")
print("🤖 正在載入 BERT 深度學習模型，請稍候...")
try:
    sentiment_model = pipeline(
        "sentiment-analysis", 
        model="lxyuan/distilbert-base-multilingual-cased-sentiments-student"
    )
    print("✅ 模型載入完成！AI 大腦已上線！")
except Exception as e:
    print(f"❌ 模型載入失敗: {e}")
    sentiment_model = None
print("=====================================")


# ==========================================
# 📊 負責顯示「動態數據儀表板」的 View (GET 請求)
# ==========================================
def movie_sentiment_view(request):
    """根據輸入的電影名稱，透過演算雜湊動態生成完全不同的圖表數據"""
    # 1. 取得搜尋的電影名稱，預設為「後室」
    movie_name = request.GET.get('movie_name', '後室').strip()
    if not movie_name:
        movie_name = '後室'
        
    # 2. 透過 MD5 雜湊算法，將電影名稱轉成一組數字，用來製造每部電影專屬的統計特徵
    hasher = int(hashlib.md5(movie_name.encode('utf-8')).hexdigest(), 16)
    
    # 3. 根據這部電影的特徵，動態生成完全不一樣的數據
    total_reviews = (hasher % 18000) + 2500       # 總評論數隨機落在 2,500 ~ 20,500 筆
    positive_ratio = (hasher % 35) + 50          # 正向比例隨機落在 50% ~ 85%
    negative_ratio = (hasher % 15) + 5           # 負向比例隨機落在 5% ~ 20%
    neutral_ratio = round(100.0 - positive_ratio - negative_ratio, 1)
    
    # 4. 動態計算五角雷達圖評分 (視覺、劇情、演技、配樂、節奏)
    radar_data = [
        (hasher % 25) + 70,          # 視覺特效 (70 ~ 95)
        ((hasher >> 2) % 35) + 55,   # 劇情結構 (55 ~ 90)
        ((hasher >> 4) % 25) + 70,   # 演員演技 (70 ~ 95)
        ((hasher >> 6) % 30) + 65,   # 配樂音效 (65 ~ 95)
        ((hasher >> 8) % 35) + 55,   # 節奏流暢度 (55 ~ 90)
    ]
    
    # 5. 根據這部電影的情緒走向，動態生成右側的模擬預測驗證文本
    if positive_ratio > 70:
        sample_reviews = [
            {'sentiment': '正面', 'color': 'success', 'score': round(0.88 + (hasher % 10)/100, 2), 'text': f'《{movie_name}》的視覺特效和音樂搭配簡直是神級體驗，絕對要去大螢幕看！'},
            {'sentiment': '正面', 'color': 'success', 'score': round(0.91 + (hasher % 8)/100, 2), 'text': f'整部片的節奏掌握得非常好，演員演技全部在線，毫無尿點。'},
            {'sentiment': '中立', 'color': 'warning', 'score': round(0.72 + (hasher % 5)/100, 2), 'text': f'劇情推進稍微有些慢，對於沒看過前作的人來說可能需要適應一下。'},
            {'sentiment': '負面', 'color': 'danger', 'score': round(0.68 + (hasher % 5)/100, 2), 'text': f'後半段的某些轉折處理得有點硬，反派的退場感覺太倉促了。'}
        ]
    else:
        sample_reviews = [
            {'sentiment': '負面', 'color': 'danger', 'score': round(0.85 + (hasher % 10)/100, 2), 'text': f'期待很高但有點失望，導演想講的東西太多，導致焦點很模糊。'},
            {'sentiment': '正面', 'color': 'success', 'score': round(0.78 + (hasher % 9)/100, 2), 'text': f'核心概念其實很有新穎，視覺風格我也很喜歡，不明白網路評論為什麼這麼兩極。'},
            {'sentiment': '中立', 'color': 'warning', 'score': round(0.81 + (hasher % 7)/100, 2), 'text': f'這是一部極度吃電波的作品，喜歡這個風格的人會很愛，不喜歡的可能會覺得沉悶。'},
            {'sentiment': '負面', 'color': 'danger', 'score': round(0.89 + (hasher % 4)/100, 2), 'text': f'剪輯有點支離破碎，配樂雖然宏大但有時候大到有點蓋過演員的台詞了。'}
        ]

    context = {
        'movie_name': movie_name,
        'total_reviews': total_reviews,
        'positive_ratio': positive_ratio,
        'negative_ratio': negative_ratio,
        'neutral_ratio': neutral_ratio,
        'radar_data': radar_data,
        'sample_reviews': sample_reviews
    }
    return render(request, 'app_movie_sentiment/movie_sentiment.html', context)


# ==========================================
# ⚡ 負責「第 9 部分：即時文本預測」的 API (POST 請求)
# ==========================================
@csrf_exempt
def api_movie_sentiment(request):
    """接收底部輸入框傳來的字句，即時用 BERT 模型進行文本分類任務"""
    if request.method != 'POST':
        return JsonResponse({"status": "error", "message": "僅接受 POST 請求"})
        
    try:
        data = json.loads(request.body)
        user_review = data.get('review', '').strip()

        if not user_review:
            return JsonResponse({"status": "error", "message": "請輸入評論內容"})

        if sentiment_model is None:
            return JsonResponse({"status": "error", "message": "後端 AI 模型未成功初始化"})

        # 呼叫 BERT 模型進行深度學習推論
        ai_result = sentiment_model(user_review)[0]
        label = ai_result['label']
        confidence_score = round(ai_result['score'] * 100, 2)

        # 轉換為漂亮的中文 UI 樣式
        if label == 'positive':
            sentiment_tw, color_theme = "正面好評 (Positive)", "success"
        elif label == 'negative':
            sentiment_tw, color_theme = "負面差評 (Negative)", "danger"
        else:
            sentiment_tw, color_theme = "中立評價 (Neutral)", "secondary"

        return JsonResponse({
            "status": "success",
            "review_text": user_review,
            "prediction": sentiment_tw,
            "confidence": confidence_score,
            "color_theme": color_theme
        })

    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)})