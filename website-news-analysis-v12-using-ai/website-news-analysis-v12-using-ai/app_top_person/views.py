from django.shortcuts import render
from django.http import JsonResponse
import pandas as pd
import os
from django.views.decorators.csrf import csrf_exempt

# 1. 顯示首頁
def home(request):
    # 傳遞分類清單給前端選單
    category_list = list(data.keys())
    return render(request, 'app_top_person/home.html', {'categories': category_list})

# 2. 載入人物資料集
csv_path = 'app_top_person/dataset/my_person_data.csv'
data = {}

try:
    df = pd.read_csv(csv_path)
    for idx, row in df.iterrows():
        data[row['category']] = eval(row['top_keys'])
    print("✨ 人物資料載入成功！")
except Exception as e:
    print(f"⚠️ 載入失敗: {e}")

# 3. API 邏輯 (與 topkeyword 類似)
@csrf_exempt
def api_get_top_person(request):
    cate = request.POST.get('category')
    topk = int(request.POST.get('topk', 10))
    
    if cate not in data:
        cate = list(data.keys())[0] if data else ""
        
    wf_pairs = data.get(cate, [])[0:topk]
    words = [w for w, f in wf_pairs]
    freqs = [f for w, f in wf_pairs]
    
    return JsonResponse({
        'chart_data': {"category": cate, "labels": words, "values": freqs},
        'wf_pairs': wf_pairs
    })
# ==========================================
# 🌟 給 AI Agent 呼叫專用的數據接口 (替身版)
# ==========================================
def get_category_topPerson(category="政治", top_k=3):
    """
    提供給 AI Agent 查詢熱門人物的暫時介面
    """
    # 這是暫時的假資料，先讓 AI 有東西可以讀取並順利開機
    # 之後你可以從老師的新版檔案中把真實的資料庫查詢邏輯複製過來貼上
    return [
        {"person": "川普", "count": 15000},
        {"person": "拜登", "count": 8500},
        {"person": "賀錦麗", "count": 6200}
    ]

