from django.shortcuts import render
from django.http import JsonResponse
import pandas as pd
import os
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt

# --- 1. 顯示網頁首頁 ---
def home(request):
    return render(request, 'app_top_keyword/home.html')

# --- 2. 啟動時自動載入資料集 ---
# 這裡會讀取你剛剛生成的 my_news_data.csv (內含 5 個分類)
csv_path = 'app_top_keyword/dataset/my_news_data.csv'

# 全域字典，用來存放分類資料
data = {}

try:
    df_topkey = pd.read_csv(csv_path, sep=',')
    for idx, row in df_topkey.iterrows():
        # 使用 eval 將字串格式的列表轉回真正的 Python 列表
        data[row['category']] = eval(row['top_keys'])
    print(f"✨ 成功載入分類：{list(data.keys())}")
except Exception as e:
    print(f"⚠️ 資料載入失敗，請先執行 my_data.py。錯誤：{e}")

# --- 3. 提供給前端圖表的 API ---
@csrf_exempt
def api_get_cate_topword(request):
    # 接收前端傳來的分類名稱 (例如：'科技') 與 顯示個數 (topk)
    cate = request.POST.get('news_category')
    topk = int(request.POST.get('topk', 10))
    
    print(f"查詢類別：{cate}, 顯示數量：{topk}")

    # 【核心邏輯】檢查類別是否存在
    if cate not in data:
        # 如果找不到該類別 (例如網頁選單寫 '產經' 但我們沒抓)，就給它第一個分類
        default_cate = list(data.keys())[0] if data else "無資料"
        print(f"⚠️ 找不到類別 '{cate}'，自動切換至 '{default_cate}'")
        cate = default_cate

    # 取得處理後的圖表資料與原始配對
    chart_data, wf_pairs = get_category_topword(cate, topk)
    
    response = {
        'chart_data': chart_data,
        'wf_pairs': wf_pairs,
    }
    return JsonResponse(response)

# --- 4. 資料處理輔助函式 ---
def get_category_topword(cate, topk=10):
    # 從字典取出該類別的資料，並切片取前 topk 個
    wf_pairs = data.get(cate, [])[0:topk]
    
    # 拆解成圖表需要的標籤 (labels) 與 數值 (values)
    words = [w for w, f in wf_pairs]
    freqs = [f for w, f in wf_pairs]
    
    chart_data = {
        "category": cate,
        "labels": words,
        "values": freqs
    }
    return chart_data, wf_pairs

print("🚀 Django 輿情分析系統 -- 準備就緒！")
