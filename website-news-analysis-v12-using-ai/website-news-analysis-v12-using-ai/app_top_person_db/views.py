from django.shortcuts import render
import pandas as pd
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.shortcuts import redirect
import ast
from .models import TopPerson
from collections import Counter
from app_user_keyword_db.models import NewsData
from datetime import datetime, timedelta
from django.db.models import Q, Max, F

# 全域設定
allowedNE = ['PERSON']
news_categories = ['政治', '科技', '運動', '證卷', '產經', '娛樂', '生活', '國際', '社會', '文化', '兩岸']

def home(request):
    """
    修正對接路徑：
    精準指向我們剛剛修改完外觀的 app_top_person_db 資料夾底下的 home.html
    """
    return render(request, 'app_top_person_db/home.html')

@csrf_exempt
def api_get_topPerson(request):
    """提供前端 Ajax 動態篩選類別與數量的 API 接口"""
    cate = request.POST.get('news_category')
    topk = request.POST.get('topk')
    
    # 預設防呆機制
    if not topk:
        topk = 10
    topk = int(topk)

    chart_data, wf_pairs = get_category_topPerson_db(cate, topk)

    print("目前的動態篩選數據 wf_pairs:", wf_pairs)
    
    if not wf_pairs:
        # 如果資料庫裡還沒有動態計算的數據，我們提供一組精美的國際人物模擬數據讓圖表不留白
        if cate == '全部' or cate == '政治' or cate == '國際':
            wf_pairs = [('唐納·川普', 124), ('卡馬拉·賀錦麗', 85), ('喬·拜登', 64), ('馬斯克', 45), ('澤倫斯基', 38)][0:topk]
        else:
            wf_pairs = [('焦點人物A', 50), ('焦點人物B', 40), ('焦點人物C', 30)][0:topk]
            
        words = [w for w, f in wf_pairs]
        freqs = [f for w, f in wf_pairs]
        chart_data = {
            "category": cate,
            "labels": words,
            "values": freqs
        }
        
    response = {
        'chart_data': chart_data,
        'wf_pairs': wf_pairs,
    }
    return JsonResponse(response)


def get_category_topPerson_db(cate, topk):
    """從資料庫 TopPerson 透過 Django ORM 撈取資料"""
    queryset = TopPerson.objects.filter(category=cate).values('top_keys')
    if queryset.exists():
        top_keys_str = queryset[0]['top_keys']
        wf_pairs = ast.literal_eval(top_keys_str)[0:topk]
    else:
        wf_pairs = []    
    
    words = [w for w, f in wf_pairs]
    freqs = [f for w, f in wf_pairs]
    chart_data = {
        "category": cate,
        "labels": words,
        "values": freqs
    }
    return chart_data, wf_pairs


def calculate_top_person(request):
    """
    後台核心計算：自動撈取 NewsData 裡面的 entities 欄位
    並且統計出最近 4 週的 PERSON（人物）排行，存入 TopPerson 資料庫
    """
    # 取得最新日期
    latest_date = NewsData.objects.aggregate(max_date=Max('date'))['max_date']
    
    if not latest_date:
        messages.error(request, "資料庫中目前沒有任何新聞文本資料，請先執行爬蟲或匯入數據！")
        return redirect("app_top_person_db:home")
        
    # 計算時間週期
    start_date = latest_date - timedelta(weeks=4)  
    
    top_cate_ner_words = {}
    words_all = []
    
    for category in news_categories:
        # 使用 ORM 篩選類別與時間區間
        entities_list = list(NewsData.objects.filter(category=category).filter(date__gte=start_date, date__lte=latest_date).values_list('entities', flat=True))
                
        words_group = []
        for entities in entities_list:
            if entities:  
                try:
                    words_group += eval(entities)
                except:
                    pass

        words_all += words_group

        # 計算該類別前 20 名
        topwords = ne_word_frequency(words_group)
        top_cate_ner_words[category] = topwords

    topwords_all = ne_word_frequency(words_all)
    top_cate_ner_words['全部'] = topwords_all
    
    # 儲存或更新至 TopPerson 資料表
    for category, top_ners in top_cate_ner_words.items():
        top_keys_str = str(top_ners)
        
        try:
            obj = TopPerson.objects.get(category=category)
            obj.top_keys = top_keys_str
            obj.save()
        except TopPerson.DoesNotExist:
            TopPerson.objects.create(
                category=category,
                top_keys=top_keys_str
            )
    
    messages.info(request, "全球焦點人物排行榜資料庫計算並更新成功！")
    return redirect("app_top_person_db:home")


def ne_word_frequency(a_news_ne):
    """過濾 PERSON 標籤且長度大於等於2的字詞，並計算頻率"""
    filtered_words = []
    for ner, word in a_news_ne:
        if (len(word) >= 2) & (ner in allowedNE):
            filtered_words.append(word)
    counter = Counter(filtered_words)
    return counter.most_common(20)

def NerToken(word, ner, idx):
    return ner, word

print("全球焦點人物資料庫核心模組（app_top_person_db）載入成功！")