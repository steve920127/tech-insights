from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import datetime

def json_mayor_page(request):
    """渲染全球焦點人物大PK的主網頁"""
    return render(request, 'app_taipei_mayor/home.html') 

@csrf_exempt
def api_get_taipei_mayor_data(request):
    """提供前端 Ajax 呼叫的全球焦點人物數據"""
    
    # 1. 設定新的人物名稱與大頭貼網址
    list_pkNames = ['唐納·川普', '卡馬拉·賀錦麗', '喬·拜登']
    list_photos = [
        'https://upload.wikimedia.org/wikipedia/commons/5/56/Donald_Trump_official_portrait.jpg',
        'https://upload.wikimedia.org/wikipedia/commons/4/41/Kamala_Harris_Vice_Presidential_Portrait.jpg',
        'https://upload.wikimedia.org/wikipedia/commons/6/68/Joe_Biden_presidential_portrait.jpg'
    ]
    
    # 2. 為每個人設定代表色 (RGBA 格式)
    list_colors = [
        'rgba(220, 53, 69, 0.6)',   # 川普 - 紅色
        'rgba(40, 167, 69, 0.6)',   # 賀錦麗 - 綠色
        'rgba(0, 123, 255, 0.6)'    # 拜登 - 藍色
    ]
    
    # 3. 媒體類別定義
    selectedCategories = ['全部', '政治', '科技', '運動', '社會', '熱門']
    
    # 4. 統計數據：[全部, 政治, 科技, 運動, 社會, 熱門] 每種類別下的報導篇數
    list_freq_news_category = [
        [109, 104, 0, 0, 0, 5],  # 川普 各分類篇數
        [85, 80, 2, 0, 0, 3],    # 賀錦麗 各分類篇數
        [64, 60, 0, 0, 1, 3]     # 拜登 各分類篇數
    ]
    
    # 總篇數與總提及次數
    list_total_articles = [109, 85, 64]
    list_total_frequency = [109, 85, 64]
    
    # 5. 情緒指標：[正面%, 中立%, 負面%]
    list_sentimentInfo = [
        [45, 35, 20],  # 川普
        [50, 30, 20],  # 賀錦麗
        [40, 42, 18]   # 拜登
    ]
    
    # 6. 生成最近 15 天的時間軸與模擬趨勢線數據 (x: 日期, y: 篇數)
    today = datetime.date.today()
    date_list = [(today - datetime.timedelta(days=i)).strftime('%Y-%m-%d') for i in range(15)]
    date_list.reverse() 
    
    trump_daily = [{'x': d, 'y': int(10 + (i % 4) * 3 + (i % 3) * -2)} for i, d in enumerate(date_list)]
    harris_daily = [{'x': d, 'y': int(5 + (i % 3) * 4)} for i, d in enumerate(date_list)]
    biden_daily = [{'x': d, 'y': int(8 + (i % 5) * 2)} for i, d in enumerate(date_list)]
    
    list_freq_daily_line_chart = [trump_daily, harris_daily, biden_daily]
    
    # 7. 打包成 JSON 回傳給前端 Ajax
    pk_data = {
        'list_pkNames': list_pkNames,
        'list_photos': list_photos,
        'list_colors': list_colors,
        'list_category': selectedCategories,
        'list_freq_news_category': list_freq_news_category,
        'list_total_articles': list_total_articles,
        'list_total_frequency': list_total_frequency,
        'list_sentiInfo': list_sentimentInfo,
        'list_freq_daily_line_chart': list_freq_daily_line_chart
    }
    
    return JsonResponse(pk_data)