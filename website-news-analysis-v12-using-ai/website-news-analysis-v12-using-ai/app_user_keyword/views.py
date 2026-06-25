from django.shortcuts import render
import pandas as pd
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from datetime import datetime, timedelta
import re
import os

# (1) 定義資料載入函數
def reload_df_data():
    global df
    # 指向你 15 天大數據產出的原始新聞檔
    csv_path = 'app_user_keyword/dataset/my_raw_news.csv'
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
    else:
        # 防呆：若檔案不存在，建立一個空 DataFrame 避免系統崩潰
        df = pd.DataFrame(columns=['category', 'title', 'pubDate'])

# 初始化載入
reload_df_data()

def home(request):
    return render(request, 'app_user_keyword/home.html')

# (2) API 核心：處理前端請求
@csrf_exempt
def api_get_top_userkey(request):
    # 取得前端傳來的參數
    userkey = request.POST.get('userkey', '')
    cate = request.POST.get('cate', '全部')
    cond = request.POST.get('cond', 'or')
    weeks = int(request.POST.get('weeks', 2))
    
    # 將輸入的關鍵字切開成列表
    key_list = userkey.split()
    
    # 每次請求前重新確認資料 (確保抓完新聞後能即時反應)
    reload_df_data()

    # (3) 執行資料過濾
    df_query = filter_dataFrame(key_list, cond, cate, weeks)

    if len(df_query) == 0:
        return JsonResponse({'error': '在此條件下找不到相關新聞。'})
    
    # (4) 取得頻率與篇數統計
    key_freq_cat, key_occurrence_cat = count_keyword(df_query, key_list)
    
    # (5) 取得折線圖趨勢數據
    key_time_freq = get_keyword_time_based_freq(df_query)

    # (6) 回傳封裝
    response = {
        'key_occurrence_cat': key_occurrence_cat,
        'key_freq_cat': key_freq_cat,
        'key_time_freq': key_time_freq,
    }

    return JsonResponse(response)

# (3) 過濾邏輯函式
def filter_dataFrame(user_keywords, cond, cate, weeks):
    # 你的 CSV 欄位是 pubDate，這裡要適配
    end_date = df.pubDate.max()
    start_date = (datetime.strptime(end_date, '%Y-%m-%d').date() - timedelta(weeks=weeks)).strftime('%Y-%m-%d')

    # 期間條件
    condition = (df.pubDate >= start_date) & (df.pubDate <= end_date) 
    
    # 類別條件
    if cate != "全部" and cate != "熱門":
        condition = condition & (df.category == cate)

    # 關鍵字邏輯 (AND / OR) - 針對 title 欄位搜尋
    if cond == 'and':
        condition = condition & df.title.apply(lambda text: all((qk in str(text)) for qk in user_keywords))
    elif cond == 'or':
        condition = condition & df.title.apply(lambda text: any((qk in str(text)) for qk in user_keywords))
        
    return df[condition]

# (4) 統計邏輯函式
# 根據你的 my_data.py 分類進行初始化
news_categories = ['政治', '科技', '運動', '社會', '熱門', '全部']

def count_keyword(df_query, query_keywords):
    cate_occurrence = {cate: 0 for cate in news_categories}
    cate_freq = {cate: 0 for cate in news_categories}

    for idx, row in df_query.iterrows():
        # 統計篇數 (Occurrence)
        if row.category in cate_occurrence:
            cate_occurrence[row.category] += 1
        cate_occurrence['全部'] += 1
        
        # 統計次數 (Frequency)
        # 利用正則表達式計算標題中關鍵字出現的總次數
        freq = sum([len(re.findall(re.escape(k), str(row.title), re.I)) for k in query_keywords])
        if row.category in cate_freq:
            cate_freq[row.category] += freq
        cate_freq['全部'] += freq

    return cate_freq, cate_occurrence

# (5) 時間軸數據處理 (Chart.js 使用)
def get_keyword_time_based_freq(df_query):
    # 將日期轉為 pandas 時序物件並統計
    query_freq = pd.DataFrame({
        'date_index': pd.to_datetime(df_query.pubDate), 
        'freq': [1 for _ in range(len(df_query))]
    })
    
    # 按天 (D) 重新採樣並加總
    data = query_freq.groupby(pd.Grouper(key='date_index', freq='D')).sum()
    
    time_data = []
    for i, idx in enumerate(data.index):
        # 格式化為 Chart.js 接受的 x, y 座標
        time_data.append({
            'x': idx.strftime('%Y-%m-%d'), 
            'y': int(data.iloc[i].freq)
        })
    return time_data

print("✅ app_user_keyword 15天檢索模組載入成功！")
