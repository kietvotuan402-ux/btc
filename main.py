
import requests
import pandas as pd
import time

# ==== Thay thông tin của bạn vào đây ====
BOT_TOKEN = "8311992812:AAFXET2STlGKpuAimk2LAvyo5zXHTyP4hFI"  # token bot của bạn
CHAT_ID = "7758312735"  # chat ID Telegram của bạn

last_sent_time = 0      # lưu thời điểm nến vừa báo
last_signal = None      # lưu tín hiệu trước đó (LONG / SHORT / None)

def send_tele(msg):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    params = {"chat_id": CHAT_ID, "text": msg}
    requests.get(url, params=params)

def get_btc_data():
    url = "https://api.binance.com/api/v3/klines?symbol=BTCUSDT&interval=30m&limit=100"
    data = requests.get(url).json()
    frame = pd.DataFrame(data, columns=[
        'time','open','high','low','close','volume','close_time','qav','num_trades','taker_base_vol','taker_quote_vol','ignore'
    ])
    frame['close'] = frame['close'].astype(float)
    return frame

def check_ema_cross():
    global last_sent_time, last_signal
    df = get_btc_data()
    df['EMA25'] = df['close'].ewm(span=25).mean()  # EMA25

    last = df.iloc[-1]
    prev = df.iloc[-2]

    # chỉ gửi khi nến mới đóng
    if last['close_time'] == last_sent_time:
        return
    last_sent_time = last['close_time']

    # Kiểm tra cắt lên / cắt xuống
    signal = None
    if prev['close'] < prev['EMA25'] and last['close'] > last['EMA25']:
        signal = "LONG"
    elif prev['close'] > prev['EMA25'] and last['close'] < last['EMA25']:
        signal = "SHORT"

    # chỉ gửi khi tín hiệu thay đổi
    if signal and signal != last_signal:
        last_signal = signal
        if signal == "LONG":
            send_tele("📈 BTC/USDT (30m): Giá vừa cắt **lên trên EMA25** → tín hiệu LONG")
        else:
            send_tele("📉 BTC/USDT (30m): Giá vừa cắt **xuống dưới EMA25** → tín hiệu SHORT")

# ==== Khởi động bot ====
send_tele("✅ Bot EMA25 (30m) đã khởi động!")

while True:
    try:
        check_ema_cross()
    except Exception as e:
        print("Lỗi:", e)
    time.sleep(60)  # check mỗi 1 phút, nhưng chỉ gửi khi nến mới đóng

    
