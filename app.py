from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from flask import render_template 
from ai_agent import handle_ai_chat
import os
#from models import Order, db # 假設你的 Model 在這



app = Flask(__name__)

# --- 前端網頁生成 ---
@app.route('/')
def index():
    return render_template('index.html')

# --- 資料庫設定 ---
# 格式：mysql+pymysql://帳號:密碼@主機地址:埠號/資料庫名稱
# 請根據你的 MySQL 設定修改 'root' 和 'password'
#app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:admin1234@localhost:3306/ecommerce'
#app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
#db = SQLAlchemy(app)
# --- 改用SQLlite ---
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'data.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


# --- 資料模型 (Model) 定義 ---
class Order(db.Model):
    __tablename__ = 'orders'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    customer_name = db.Column(db.String(100), nullable=False)
    product_name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    total_price = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, paid, shipped, cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 轉換成字典格式，方便 JSON 輸出
    def to_dict(self):
        return {
            "id": self.id,
            "customer_name": self.customer_name,
            "product_name": self.product_name,
            "quantity": self.quantity,
            "total_price": self.total_price,
            "status": self.status,
            "created_at": self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }

# 初始化資料表（如果不存在的話會自動建立）
with app.app_context():
    db.create_all()

# --- RESTful API 路由設定 ---

# 1. 查詢所有訂單 (READ ALL)
@app.route('/api/orders', methods=['GET'])
def get_orders():
    orders = Order.query.all()
    return jsonify([order.to_dict() for order in orders]), 200

# 2. 查詢單一訂單 (READ ONE)
@app.route('/api/orders/<int:order_id>', methods=['GET'])
def get_order(order_id):
    order = Order.query.get_or_404(order_id)
    return jsonify(order.to_dict()), 200

# 3. 新增訂單 (CREATE)
@app.route('/api/orders', methods=['POST'])
def create_order():
    data = request.get_json()
    
    qty = int(data.get('quantity', 1))
    unit_price = float(data['total_price']) # 假設前端傳來的是單價
    
    new_order = Order(
        customer_name=data['customer_name'],
        product_name=data['product_name'],
        quantity=qty,
        total_price=unit_price * qty, # 後端直接算好總價存進 DB
        status=data.get('status', 'pending')
    )
    
    # 簡單的防呆驗證
    required_fields = ['customer_name', 'product_name', 'total_price']
    if not all(field in data for field in required_fields):
        return jsonify({"message": "缺少必要欄位"}), 400
        
    new_order = Order(
        customer_name=data['customer_name'],
        product_name=data['product_name'],
        quantity=data.get('quantity', 1),
        total_price=data['total_price'],
        status=data.get('status', 'pending')
    )
    
    db.session.add(new_order)
    db.session.commit()
    
    return jsonify({"message": "訂單建立成功", "order": new_order.to_dict()}), 201

# 4. 修改訂單 (UPDATE)
@app.route('/api/orders/<int:order_id>', methods=['PUT'])
def update_order(order_id):
    order = Order.query.get_or_404(order_id)
    data = request.get_json()
    
    # 更新欄位，如果 request 沒帶該欄位就維持原樣
    order.customer_name = data.get('customer_name', order.customer_name)
    order.product_name = data.get('product_name', order.product_name)
    order.quantity = data.get('quantity', order.quantity)
    order.total_price = data.get('total_price', order.total_price)
    order.status = data.get('status', order.status)
    
    db.session.commit()
    
    return jsonify({"message": "訂單更新成功", "order": order.to_dict()}), 200

# 5. 刪除訂單 (DELETE)
@app.route('/api/orders/<int:order_id>', methods=['DELETE'])
def delete_order(order_id):
    order = Order.query.get_or_404(order_id)
    
    db.session.delete(order)
    db.session.commit()
    
    return jsonify({"message": f"訂單 {order_id} 已成功刪除"}), 200

# AI 自然語言調用API
# app.py
@app.route('/api/ai/chat', methods=['POST'])
def ai_chat():
    user_input = request.json.get('message', '')
    ai_result = handle_ai_chat(user_input)
    
    # 這裡就是把資料「秀在畫面上」的關鍵轉接點
    if ai_result["action"] == "query_orders":
        name = ai_result["params"].get("customer_name")
        # 查詢資料庫 (模糊比對)
        orders = Order.query.filter(Order.customer_name.like(f'%{name}%')).all()
        
        # 將資料庫物件轉成字典清單
        order_list = []
        for o in orders:
            order_list.append({
                "id": o.id,
                "customer_name": o.customer_name,
                "product_name": o.product_name,
                "quantity": o.quantity,
                "total_price": o.total_price,
                "status": o.status
            })
            
        return jsonify({
            "reply": f"已為您找到 {len(orders)} 筆關於 {name} 的訂單。",
            "action": "refresh_table", # 通知前端：該更新表格了
            "data": order_list         # 這是要顯示的資料
        })

    return jsonify({"reply": ai_result["reply"], "action": "none"})

if __name__ == '__main__':
    app.run(debug=True)