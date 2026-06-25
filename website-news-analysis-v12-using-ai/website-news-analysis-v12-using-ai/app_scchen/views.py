from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
import pandas as pd
import os

# 1. 定義資料路徑（指向你爬蟲產出的原始新聞）
RAW_DATA_PATH = "app_scchen/dataset/my_raw_news.csv"

# 全域變數用來存放封裝後的數據
data = {}

def load_data_trump():
    global data
    try:
        # 讀取原始數據
        df = pd.read_csv(RAW_DATA_PATH)
        
        # --- 核心：過濾川普新聞 ---
        df_trump = df[df['title'].str.contains('川普', case=False)].copy()
        
        # --- A. 準備 Vos Summary (總篇數與次數) ---
        num_occurrence = len(df_trump)
        num_frequency = df_trump['title'].str.count('川普').sum()
        # 川普的官方照片
        photo_url = "https://upload.wikimedia.org/wikipedia/commons/5/56/Donald_Trump_official_portrait.jpg"
        
        # --- B. 準備分類統計 (Bar Chart) ---
        cate_counts = df_trump['category'].value_counts()
        
        # --- C. 準備時間趨勢 (Line Chart) ---
        df_date = df_trump.groupby('pubDate').size().reset_index(name='count')
        # 格式化為老師前端需要的日期格式列表
        line_data = [{"x": row['pubDate'], "y": int(row['count'])} for _, row in df_date.iterrows()]

        # --- D. 依照老師原本的格式封裝到 data 字典 ---
        data = {
            'vos_summary': {
                'num_occurrence': num_occurrence,
                'num_frequency': int(num_frequency),
                'photo_url': photo_url
            },
            'vos_article_count_by_category': {
                'category': list(cate_counts.index),
                'article_count': [int(v) for v in cate_counts.values]
            },
            'vos_frequency_date_based': line_data,
            # 提供給 Django Template 繪製表格用 (對應老師的 for 迴圈)
            'article_count_for_django': list(cate_counts.items())
        }
        print("✨ 川普聲量數據分析完成！")
    except Exception as e:
        print(f"⚠️ 數據分析失敗，請檢查 {RAW_DATA_PATH} 是否存在。錯誤：{e}")
        # 給予空資料避免程式崩潰
        data = {'article_count_for_django': [], 'vos_summary': {}}

# 初始化加載
load_data_trump()

def home(request):
    print("Trump home was called!")
    # 使用老師習慣的 Django Template 傳參方式
    return render(request, "app_scchen/home.html", {
        "article_count_for_django": data.get('article_count_for_django', []),
        "target_name": "唐納·川普 (Donald Trump)"
    })

@csrf_exempt
def api_chen_shih_chung(request):
    print("api_trump_data was called!")
    return JsonResponse(data)

print("app_scchen (Trump Version) was loaded!")
