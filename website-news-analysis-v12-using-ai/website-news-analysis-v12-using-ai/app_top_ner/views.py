from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import pandas as pd
import jieba.posseg as pseg
from collections import Counter
import os

def home(request):
    return render(request, 'app_top_ner/home.html')

@csrf_exempt
def api_get_ner_topword(request):
    cate = request.POST.get('news_category')
    topk = int(request.POST.get('topk', 20))
    ner_tag = request.POST.get('ner_value', 'nr')

    csv_path = 'app_top_ner/dataset/my_raw_news.csv'
    
    print(f"--- 🚀 NER 診斷開始 ---")
    print(f"要求類別: {cate}, 要求類型: {ner_tag}")

    try:
        if not os.path.exists(csv_path):
            print(f"❌ 錯誤：找不到檔案 {csv_path}")
            return JsonResponse({'data': {'wf_pairs': []}})
            
        df = pd.read_csv(csv_path)
        print(f"✅ 成功讀取 CSV，總共 {len(df)} 筆資料")
        print(f"📊 CSV 內有的分類：{df['category'].unique()}")

        # 1. 篩選類別
        if cate != '熱門' and cate != '全部':
            df = df[df['category'] == cate]
            print(f"🔍 篩選【{cate}】後，剩餘 {len(df)} 筆")
            
        if df.empty:
            print(f"⚠️ 篩選後資料為空，請檢查分類名稱是否完全一致！")
            return JsonResponse({'data': {'wf_pairs': []}})

        # 2. NLP 分析
        all_titles = " ".join(df['title'].astype(str).tolist())
        words = pseg.cut(all_titles)
        
        # 抓取實體
        ner_list = []
        for w, t in words:
            if t == ner_tag and len(w) > 1:
                ner_list.append(w)
        
        counts = Counter(ner_list).most_common(topk)
        print(f"💡 辨識結果：抓到 {len(ner_list)} 個實體，前三名為: {counts[:3]}")

        # 3. 回傳
        if not counts:
            return JsonResponse({'data': {'wf_pairs': []}})

        max_f = counts[0][1]
        return JsonResponse({
            'data': {
                'wf_pairs': counts,
                'data_barchart': {
                    "category": f"{cate}-{ner_tag}",
                    "labels": [w for w, f in counts],
                    "values": [f for w, f in counts]
                },
                'data_cloud': [{"text": w, "size": int((f / max_f) * 40) + 15} for w, f in counts]
            }
        })

    except Exception as e:
        print(f"❌ 發生崩潰：{e}")
        return JsonResponse({'data': {'wf_pairs': []}})