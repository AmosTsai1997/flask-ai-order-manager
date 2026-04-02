// static/js/chatbox.js
async function sendMessage() {
    const input = document.getElementById('chatInput');
    const box = document.getElementById('chatBox');
    const msg = input.value;
    if (!msg) return;

    appendMessage('user', msg);
    input.value = '';

    const res = await fetch('/api/ai/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: msg })
    });
    
    // static/js/chatbox.js 裡面的 sendMessage 結尾
const result = await res.json();
appendMessage('ai', result.reply);

// 判斷動作：如果後端說要更新表格
if (result.action === 'refresh_table') {
    const tbody = document.getElementById('orderTable'); // 確保你的 <tbody> ID 正確
    tbody.innerHTML = ''; // 清空舊資料
    
    // 重新渲染 AI 查到的資料
    result.data.forEach(order => {
        // 這裡套用你之前的 Badge 顏色邏輯 (簡化示範)
        tbody.innerHTML += `
            <tr>
                <td>#${order.id}</td>
                <td>${order.customer_name}</td>
                <td>${order.product_name}</td>
                <td>${order.quantity}</td>
                <td>$${order.total_price.toLocaleString()}</td>
                <td><span class="badge bg-primary">${order.status}</span></td>
                <td>...按鈕略...</td>
            </tr>
        `;
    });
}
}

function appendMessage(role, text) {
    const box = document.getElementById('chatBox');
    const div = document.createElement('div');
    div.className = `mb-2 p-2 rounded ${role === 'user' ? 'bg-light text-dark shadow-sm' : 'bg-primary text-white'}`;
    div.style.maxWidth = "80%";
    div.style.marginLeft = role === 'user' ? 'auto' : '0';
    div.innerText = text;
    box.appendChild(div);
    box.scrollTop = box.scrollHeight;
}