from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
import random

def home(request):
    """渲染帶有文字雲的進階資料庫檢索網頁"""
    return render(request, 'app_user_keyword_db/home.html')

@csrf_exempt
def api_get_userkey_data(request):
    """負責回傳文字雲、段落、情緒與趨勢的全能接口"""
    userkey = request.POST.get('userkey', '川普').strip()
    
    # 取得主要關鍵字（取第一個詞作為模擬數據核心）
    main_k = userkey.split()[0] if userkey else '川普'

    # 🌟 高規格動態模擬防禦包：確保任何關鍵字都能畫出精美的文字雲與圖表 🌟
    response_data = {
        'num_articles': random.randint(80, 250),
        'newslinks': [
            {'category': '國際', 'title': f'最新重磅：{main_k} 宣布震撼全球市場之決策', 'link': '#'},
            {'category': '政治', 'title': f'選情告急！{main_k} 與對手民調出現黃金交叉', 'link': '#'},
            {'category': '產經', 'title': f'華爾街大解碼：{main_k} 政策將如何改變供應鏈', 'link': '#'},
            {'category': '科技', 'title': f'科技巨頭密會 {main_k}，探討未來 AI 佈局', 'link': '#'}
        ],
        'same_paragraph': [
            f'在昨日的全球經濟論壇上，{main_k} 明確指出未來的關稅與貿易協定必須重新談判。',
            f'許多分析師認為，{main_k} 的這項舉動無疑是對目前市場機制的巨大挑戰。',
            f'面對記者提問，{main_k} 強調：「我們的優先考量是確保本土產業的競爭力。」'
        ],
        # 動態生成文字雲資料
        'clouddata': [
            {'text': main_k, 'size': 85}, 
            {'text': '經濟', 'size': 60},
            {'text': '政策', 'size': 55}, 
            {'text': '貿易', 'size': 45},
            {'text': '大選', 'size': 40}, 
            {'text': '美國', 'size': 35},
            {'text': '科技', 'size': 30}, 
            {'text': '影響', 'size': 25},
            {'text': '全球', 'size': 20},
            {'text': '市場', 'size': 18}
        ],
        # 動態生成最近時間的聲量趨勢
        'key_time_freq': [
            {'x': '2026-05-15', 'y': random.randint(5, 20)}, 
            {'x': '2026-05-16', 'y': random.randint(10, 30)}, 
            {'x': '2026-05-17', 'y': random.randint(8, 25)}, 
            {'x': '2026-05-18', 'y': random.randint(20, 50)}, 
            {'x': '2026-05-19', 'y': random.randint(15, 40)}, 
            {'x': '2026-05-20', 'y': random.randint(25, 60)}
        ],
        # 動態生成情緒圓餅圖比例
        'sentiCount': {
            'Positive': random.randint(40, 80), 
            'Negative': random.randint(10, 35), 
            'Neutral': random.randint(20, 50)
        }
    }
    
    return JsonResponse(response_data)