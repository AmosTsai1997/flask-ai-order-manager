# ai_agent.py
import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# 定義工具：這裡的描述 (Docstring) 是給 AI 讀的，越清楚越好
def query_orders(customer_name: str):
    """根據客戶姓名查詢訂單資料。"""
    return {"action": "query_orders", "customer_name": customer_name}

def delete_order(order_id: int):
    """根據訂單 ID (整數) 刪除特定的訂單。"""
    return {"action": "delete_order", "order_id": order_id}

# ai_agent.py
def handle_ai_chat(user_message):
    try:
        # 使用你目前唯一能動的模型名稱
        model = genai.GenerativeModel(
            model_name='gemini-2.5-flash', 
            tools=[query_orders, delete_order]
        )
        
        chat = model.start_chat()
        response = chat.send_message(user_message)
        
        # 關鍵：檢查 AI 是否真的觸發了 Function Call
        part = response.candidates[0].content.parts[0]
        
        if part.function_call:
            # 如果 AI 決定呼叫 query_orders
            return {
                "action": part.function_call.name, 
                "params": dict(part.function_call.args),
                "reply": f"好的，正在搜尋 {part.function_call.args.get('customer_name')} 的訂單..."
            }
        
        # 如果 AI 只是在聊天，沒有觸發工具
        return {"action": "none", "reply": response.text}

    except Exception as e:
        print(f"AI Error: {e}")
        return {"action": "none", "reply": f"系統異常：{str(e)}"}