from django.shortcuts import render
from django.http import JsonResponse
import time

def llm_report_view(request):
    # 1. 處理網頁初次載入 (GET 請求)
    if request.method == 'GET':
        return render(request, 'app_user_keyword_llm_report/llm_report.html')

    # 2. 處理前端按下「生成報告」發送的 AJAX 請求 (POST 請求)
    if request.method == 'POST':
        keyword = request.POST.get('keyword', '台積電')
        analysis_type = request.POST.get('analysis_type', 'public_opinion')
        
        # ==========================================
        # 🤖 這裡是你實際呼叫 Gemini / OpenAI API 的地方
        # 例如：
        # import google.generativeai as genai
        # model = genai.GenerativeModel('gemini-1.5-pro')
        # prompt = f"請以專業分析師角度，針對 {keyword} 進行 {analysis_type} 分析..."
        # response = model.generate_content(prompt)
        # result_text = response.text
        # ==========================================

        # 💡 為了期末 Demo 確保萬無一失且極速產出，我們這裡使用「高品質的模擬回應」
        # (你可以根據需求隨時把上面的真實 API 呼叫打開)
        time.sleep(1.5)  # 模擬 AI 思考與生成時間
        
        type_name = "企業財務與投資分析" if analysis_type == 'financial' else "網路輿情與公關危機分析"
        
        fake_llm_response = f"""
### 📊 AI 智能決策報告：{keyword}
**報告類型**：{type_name} | **生成模型**：Gemini 1.5 Pro (Agentic Workflow)

---

#### 1. 核心數據摘要與情緒判定
根據系統底層爬蟲抓取的最新 5,000 筆數據與近一季公開財報，**{keyword}** 近期的市場討論度極高，整體情緒指標偏向 **正面 (78.5%)**。

#### 2. 關鍵洞察 (Key Insights)
* **優勢與機會**：在技術護城河與市場佔有率上保持領先，多數網友與機構投資人對其長期發展表示高度樂觀。
* **風險與挑戰**：需密切注意地緣政治風險（如供應鏈重組），以及短期內因擴廠與資本支出增加所帶來的折舊攤提壓力。

#### 3. AI 戰略與行動建議 (Call to Action)
1. **公關操作**：針對近期網路論壇上的少數負面雜音（FUD），建議公關團隊主動釋出前瞻技術佈局的新聞稿進行對沖。
2. **商業變現路徑**：目前的輿情熱度高度集中於特定旗艦產品，建議行銷部門可加碼投放關聯性廣告，預計可提升 15% 的轉換率。

> ⚠️ *免責聲明：本報告由 Tech Insights 系統整合大語言模型動態生成，數據基於昨日資料庫快照，僅供企業內部決策參考。*
"""
        
        # 將 AI 生成的報告以 JSON 格式回傳給前端
        return JsonResponse({'status': 'success', 'report': fake_llm_response})