import streamlit as st
from PIL import Image
import io

# 1. 網頁頁面配置
st.set_page_config(
    page_title="專業 PNG 轉 GIF 工具 (網頁版)",
    page_icon="🖼️",
    layout="wide"
)

# --- 側邊欄設定區 ---
with st.sidebar:
    st.header("⚙️ 設定參數")
    
    # 幀率與循環設定
    duration = st.slider("每幀間隔時間 (毫秒)", min_value=10, max_value=1000, value=200, step=10)
    loop = st.number_input("循環次數 (0 為無限循環)", min_value=0, max_value=100, value=0)
    
    st.divider()
    
    # 尺寸模式切換
    size_mode = st.selectbox("輸出尺寸模式", ["維持原始尺寸", "自定義寬度"])
    
    target_width = None
    if size_mode == "自定義寬度":
        target_width = st.number_input("輸出寬度 (像素)", min_value=10, max_value=5000, value=500)
    
    st.info("提示：若圖片數量多或解析度高，建議使用「自定義寬度」以減少檔案大小。")

# --- 主畫面區 ---
st.title("🖼️ 專業 PNG 轉 GIF 網頁工具")
st.write("上傳多張 PNG 圖片，快速合成為動畫 GIF。支援跨平台（Windows/Mac）使用。")

# 檔案上傳器
uploaded_files = st.file_uploader(
    "請選擇並上傳 PNG 圖片 (支援批次選取)", 
    type=["png"], 
    accept_multiple_files=True
)

if uploaded_files:
    # 按照檔名排序，確保動畫順序正確
    uploaded_files.sort(key=lambda x: x.name)
    
    st.subheader(f"📸 已讀取 {len(uploaded_files)} 張圖片")
    
    # 圖片預覽列 (顯示前 10 張)
    preview_cols = st.columns(5)
    for idx, file in enumerate(uploaded_files[:10]):
        with preview_cols[idx % 5]:
            st.image(file, caption=file.name, use_container_width=True)
    
    if len(uploaded_files) > 10:
        st.caption(f"... 以及其餘 {len(uploaded_files) - 10} 張圖片")

    st.divider()

    # --- 生成邏輯 ---
    if st.button("🚀 開始生成 GIF", type="primary", use_container_width=True):
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        try:
            frames = []
            total_files = len(uploaded_files)
            
            for i, file in enumerate(uploaded_files):
                # 更新進度條
                progress = (i + 1) / total_files
                progress_bar.progress(progress)
                status_text.text(f"正在處理第 {i+1}/{total_files} 張圖片...")
                
                # 開啟圖片並確保為 RGBA
                img = Image.open(file).convert("RGBA")
                
                # 處理尺寸調整
                if size_mode == "自定義寬度" and target_width:
                    w_percent = (target_width / float(img.size[0]))
                    h_size = int((float(img.size[1]) * float(w_percent)))
                    img = img.resize((target_width, h_size), Image.Resampling.LANCZOS)
                
                # 核心修正：將 RGBA 轉為調色盤模式 (P mode)，解決 invalid palette size 問題
                # Image.ADAPTIVE 會根據圖片色彩自動計算最優的 256 色
                img_p = img.convert("P", palette=Image.ADAPTIVE, dither=Image.FLOYDSTEINBERG)
                frames.append(img_p)

            # 將生成的 GIF 存入記憶體緩衝區
            buf = io.BytesIO()
            frames[0].save(
                buf,
                format="GIF",
                save_all=True,
                append_images=frames[1:],
                duration=duration,
                loop=loop,
                optimize=True,
                disposal=2  # 清除背景，避免透明圖片疊影
            )
            
            status_text.success("✅ GIF 生成成功！")
            
            # 顯示結果預覽與下載
            res_col1, res_col2 = st.columns([1, 1])
            
            with res_col1:
                st.subheader("動畫預覽")
                st.image(buf.getvalue())
            
            with res_col2:
                st.subheader("下載檔案")
                st.download_button(
                    label="📥 點我下載生成的 GIF",
                    data=buf.getvalue(),
                    file_name="converted_animation.gif",
                    mime="image/gif",
                    use_container_width=True
                )
                
        except Exception as e:
            st.error(f"發生錯誤：{str(e)}")
            st.info("請檢查上傳的圖片是否損壞，或嘗試減少圖片尺寸。")