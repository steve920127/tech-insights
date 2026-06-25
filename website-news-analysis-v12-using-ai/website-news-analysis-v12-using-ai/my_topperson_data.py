import requests
from bs4 import BeautifulSoup
import jieba.posseg as pseg
import pandas as pd
import os
import time

# 1. RSS 頻道設定
rss_channels = {
    '熱門': 'https://news.google.com/rss?hl=zh-TW&gl=TW&ceid=TW:zh-Hant',
    '政治': 'https://news.google.com/rss/search?q=政治&hl=zh-TW&gl=TW&ceid=TW:zh-Hant',
    '科技': 'https://news.google.com/rss/search?q=科技&hl=zh-TW&gl=TW&ceid=TW:zh-Hant',
    '運動': 'https://news.google.com/rss/search?q=運動&hl=zh-TW&gl=TW&ceid=TW:zh-Hant',
    '社會': 'https://news.google.com/rss/search?q=社會&hl=zh-TW&gl=TW&ceid=TW:zh-Hant'
}

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
all_results = []

print("🚀 開始執行【熱門人物】抓取作業...")

for category, url in rss_channels.items():
    try:
        time.sleep(1)
        res = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(res.text, 'xml')
        items = soup.find_all('item')
        titles = [item.title.text.rsplit(' - ', 1)[0] for item in items]
        
        if titles:
            all_text = " ".join(titles)
            
            # --- 核心邏輯：過濾人名 ---
            words = pseg.cut(all_text)
            person_list = []
            for word, flag in words:
                # nr 代表人名，且長度至少要 2 個字（過濾掉單姓）
                if flag == 'nr' and len(word) >= 2:
                    person_list.append(word)
            
            # 計算人名出現次數
            from collections import Counter
            person_counts = Counter(person_list).most_common(50) # 取前 50 名
            
            all_results.append({
                'category': category,
                'top_keys': str(person_counts) # 格式為 [('人名', 次數), ...]
            })
            print(f"✅ 【{category}】人物抓取成功！")

    except Exception as e:
        print(f"❌ 【{category}】發生錯誤: {e}")

# 2. 存檔至 app_top_person 的 dataset
if all_results:
    df = pd.DataFrame(all_results)
    # ⚠️ 注意資料夾路徑換成了 app_top_person
    save_path = 'app_top_person/dataset/my_person_data.csv'
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    df.to_csv(save_path, index=False, encoding='utf-8-sig')
    print(f"\n✨ 人物資料集已更新：{save_path}")