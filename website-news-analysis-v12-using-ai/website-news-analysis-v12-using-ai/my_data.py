import requests
from bs4 import BeautifulSoup
import jieba.analyse
import jieba.posseg as pseg
import pandas as pd
import os
import time
from collections import Counter

# 1. 設定搜尋組合 (精確控制在 15 天 when:15d)
# 透過多組關鍵字聯防，確保各分類的數據量充足
search_configs = {
    '政治': ['政治 when:15d', '選舉 when:15d', '立法院 when:15d', '川普 when:15d'],
    '科技': ['科技 when:15d', 'AI when:15d', '輝達 when:15d', '半導體 when:15d'],
    '運動': ['運動 when:15d', 'MLB when:15d', 'NBA when:15d', '大谷翔平 when:15d'],
    '社會': ['社會新聞 when:15d', '交通 when:15d', '警政 when:15d'],
    '熱門': ['台灣焦點 when:15d', '新聞排行 when:15d']
}

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
all_news_list = []

print("🚀 啟動 15 天全站大數據同步作業...")

# --- 第一階段：大規模抓取原始資料 ---
for category, keywords in search_configs.items():
    for q in keywords:
        url = f'https://news.google.com/rss/search?q={q}&hl=zh-TW&gl=TW&ceid=TW:zh-Hant'
        try:
            time.sleep(0.3) 
            res = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(res.text, 'xml')
            items = soup.find_all('item')
            for item in items:
                title = item.title.text.rsplit(' - ', 1)[0]
                pub_date = pd.to_datetime(item.pubDate.text).strftime('%Y-%m-%d')
                all_news_list.append({
                    'category': category,
                    'title': title,
                    'pubDate': pub_date
                })
            print(f"✅ 已抓取：{category} > {q}")
        except Exception as e:
            print(f"❌ 抓取失敗 {q}: {e}")

# 去除重複，確保數據純淨
df_raw = pd.DataFrame(all_news_list).drop_duplicates(subset=['title'])
print(f"\n📊 同步完成，15 天內共計獲得 {len(df_raw)} 則不重複新聞。")

# --- 第二階段：分發原始資料集 (給 scchen、top_ner、user_keyword 等使用) ---
apps_needing_raw = ['app_scchen', 'app_top_ner', 'app_user_keyword', 'app_user_keyword_association']
for app in apps_needing_raw:
    target_path = os.path.join(app, 'dataset')
    os.makedirs(target_path, exist_ok=True)
    df_raw.to_csv(os.path.join(target_path, 'my_raw_news.csv'), index=False, encoding='utf-8-sig')
    print(f"📂 原始檔已分發至：{app}")

# --- 第三階段：加工「老師要求的 NER 預算報表」 (給 top_ner 使用) ---
# 產出包含 PERSON, LOC, ORG 的格式
ner_map = {'PERSON': 'nr', 'LOC': 'ns', 'ORG': 'nt', 'WORK_OF_ART': 'nw'}
ner_final_rows = []

for tag_name, tag_code in ner_map.items():
    category_summary = []
    for cate in search_configs.keys():
        titles = " ".join(df_raw[df_raw['category'] == cate]['title'].tolist())
        words = pseg.cut(titles)
        entities = [w for w, t in words if t == tag_code and len(w) > 1]
        counts = Counter(entities).most_common(50)
        category_summary.append((cate, counts))
    
    ner_final_rows.append({'ne_name': tag_name, 'top_keys': str(category_summary)})

ner_report_path = 'app_top_ner/dataset/news_topkey_by_ner_and_category.csv'
pd.DataFrame(ner_final_rows).to_csv(ner_report_path, index=False, encoding='utf-8-sig')
print(f"📄 NER 預算報表已更新：{ner_report_path}")

# --- 第四階段：同步更新熱門排行 (給 top_keyword、top_person 使用) ---
# 1. 熱門關鍵字 (TF-IDF)
kw_data = []
for cate in search_configs.keys():
    titles = " ".join(df_raw[df_raw['category'] == cate]['title'].tolist())
    tags = jieba.analyse.extract_tags(titles, topK=50, withWeight=True)
    kw_data.append({'category': cate, 'top_keys': str([(w, int(f*100)) for w, f in tags])})
os.makedirs('app_top_keyword/dataset/', exist_ok=True)
pd.DataFrame(kw_data).to_csv('app_top_keyword/dataset/my_news_data.csv', index=False, encoding='utf-8-sig')

# 2. 熱門人物 (詞性過濾)
person_data = []
for cate in search_configs.keys():
    titles = " ".join(df_raw[df_raw['category'] == cate]['title'].tolist())
    words = pseg.cut(titles)
    names = [w for w, t in words if t == 'nr' and len(w) >= 2]
    person_data.append({'category': cate, 'top_keys': str(Counter(names).most_common(50))})
os.makedirs('app_top_person/dataset/', exist_ok=True)
pd.DataFrame(person_data).to_csv('app_top_person/dataset/my_person_data.csv', index=False, encoding='utf-8-sig')

print("\n✨ 全站 15 天週期大數據全自動更新完成！所有模組皆已通電。")