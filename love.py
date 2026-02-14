import streamlit as st
import sqlite3
from datetime import datetime
import base64
import time # Добавляем для работы счетчика

# 1. Настройка страницы
st.set_page_config(page_title="Наша Книга ❤️", page_icon="💖", layout="centered")

# --- ВАША ДАТА НАЧАЛА (Измени на свою!) ---
START_DATE = datetime(2023, 7, 25, 13, 0, 0) # Год, месяц, день, час, минута

# --- SVG ИКОНКИ ---
HEART_ICON = '<svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#D53F8C" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" style="display:inline-block; vertical-align:middle;"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"></path></svg>'
TRASH_ICON = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#A0AEC0" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path></svg>'

# --- СТИЛИ ---
st.markdown("""
    <style>
    .stApp { background-color: #FDF2F8; }
    header, footer, .stDeployButton { visibility: hidden !important; }
    
    .brand-section {
        width: 100%; display: flex; flex-direction: column;
        align-items: center; justify-content: center;
        text-align: center; padding: 40px 0 10px 0;
    }

    .main-title {
        color: #D53F8C; font-size: 48px; font-weight: bold;
        margin-bottom: 10px; font-family: sans-serif;
        display: flex; align-items: center; gap: 15px;
    }

    .timer-text {
        color: #718096; font-size: 18px; font-weight: 500;
        margin-bottom: 25px; font-family: monospace;
    }

    .custom-add-btn {
        background-color: #E2E8F0; color: #4A5568 !important; border-radius: 12px;
        padding: 10px 25px; text-decoration: none !important; font-weight: 600;
        text-transform: uppercase; font-size: 12px; transition: 0.3s;
        display: inline-block; border: none;
    }
    .custom-add-btn:hover { background-color: #CBD5E0; }

    .memory-card {
        background-color: white; border-radius: 30px; padding: 25px;
        margin-top: 25px; box-shadow: 0 10px 30px rgba(213, 63, 140, 0.08);
        position: relative;
    }
    </style>
""", unsafe_allow_html=True)

# 2. База данных
conn = sqlite3.connect("our_love_book_final.db")
conn.execute("CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY, t TEXT, txt TEXT, img BLOB, d TEXT)")
conn.commit()

def get_b64(data):
    if data: return f"data:image/png;base64,{base64.b64encode(data).decode()}"
    return ""

# --- 3. ШАПКА ---
st.markdown(f"""
<div class="brand-section" translate="no">
    <div class="main-title">
        {HEART_ICON} <span>Наша Книга</span> {HEART_ICON}
    </div>
</div>
""", unsafe_allow_html=True)

# --- ЖИВОЙ СЧЕТЧИК ---
timer_placeholder = st.empty() # Создаем пустое место для таймера

# Функция для расчета времени
def update_timer():
    diff = datetime.now() - START_DATE
    days = diff.days
    hours, remainder = divmod(diff.seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{days}д {hours}ч {minutes}м {seconds}с вместе"

# --- 4. КНОПКА И ЛОГИКА ---
st.markdown(f'<div style="text-align:center;"><a href="?action=add" class="custom-add-btn" target="_self">Добавить воспоминание</a></div>', unsafe_allow_html=True)

params = st.query_params
if params.get("action") == "add":
    with st.form("main_form"):
        st.write("### ✨ Новый момент")
        title = st.text_input("Название")
        text = st.text_area("Ваша история")
        file = st.file_uploader("Загрузить фото", type=['jpg', 'png'])
        if st.form_submit_button("СОХРАНИТЬ"):
            if title:
                img_blob = file.read() if file else None
                conn.execute("INSERT INTO posts (t, txt, img, d) VALUES (?,?,?,?)", 
                             (title, text, img_blob, datetime.now().strftime("%d.%m.%Y")))
                conn.commit()
                st.query_params.clear()
                st.rerun()

if "del_id" in params:
    conn.execute("DELETE FROM posts WHERE id=?", (params["del_id"],))
    conn.commit()
    st.query_params.clear()
    st.rerun()

# --- 5. ВЫВОД КАРТОЧЕК ---
rows = conn.execute("SELECT * FROM posts ORDER BY id DESC").fetchall()
for row in rows:
    img_tag = f'<img src="{get_b64(row[3])}" style="width:100%; border-radius:20px; margin:15px 0; display:block;">' if row[3] else ""
    card_html = (
        f'<div class="memory-card" translate="no">'
        f'<a href="?del_id={row[0]}" style="position: absolute; top: 25px; right: 25px;" target="_self">{TRASH_ICON}</a>'
        f'<div style="display: flex; align-items: center; gap: 10px; color: #2D3748; font-size: 24px; font-weight: 700;">❤️ {row[1]}</div>'
        f'<div style="color: #A0AEC0; font-size: 13px; margin: 5px 0 15px 35px;">{row[4]}</div>'
        f'<hr style="border: 0; border-top: 1px solid #F3F4F6; margin: 10px 0;">'
        f'{img_tag}'
        f'<div style="color: #4A5568; font-size: 16px; line-height: 1.6; margin-top: 15px; white-space: pre-wrap;">{row[2]}</div>'
        f'<div style="color: #D53F8C; font-size: 14px; font-weight: 600; margin-top: 20px; font-style: italic;">💝 Любимка</div>'
        f'</div>'
    )
    st.markdown(card_html, unsafe_allow_html=True)

# --- ЗАПУСК ТАЙМЕРА (в самом конце) ---
# Это заставляет таймер тикать без перезагрузки всей страницы
while True:
    timer_placeholder.markdown(f'<div class="timer-text" style="text-align:center;">{update_timer()}</div>', unsafe_allow_html=True)
    time.sleep(1)