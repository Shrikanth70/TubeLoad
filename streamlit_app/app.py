import os
import re
import tempfile
import time
import streamlit as st
import yt_dlp

# Auto-install and add ffmpeg to PATH if missing from system
try:
    import static_ffmpeg
    static_ffmpeg.add_paths()
except Exception:
    pass

# Page configuration
st.set_page_config(
    page_title="TubeFetch AI - Streamlit",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Glassmorphic CSS Styling
CUSTOM_CSS = """
<style>
/* Main Dark Theme Background & Fonts */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* Glassmorphism Card Container Styling for Native Streamlit Containers */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(21, 28, 44, 0.75) !important;
    backdrop-filter: blur(16px) !important;
    -webkit-backdrop-filter: blur(16px) !important;
    border: 1px solid rgba(255, 255, 255, 0.08) !important;
    border-radius: 16px !important;
    padding: 24px !important;
    margin-bottom: 20px !important;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37) !important;
}

/* Text Input Styling */
div[data-baseweb="input"] {
    background-color: rgba(11, 15, 25, 0.8) !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    border-radius: 12px !important;
    color: #f8fafc !important;
}

div[data-baseweb="select"] > div {
    background-color: rgba(11, 15, 25, 0.8) !important;
    border-radius: 12px !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
}

.gradient-header {
    background: linear-gradient(135deg, #a855f7 0%, #6366f1 50%, #3b82f6 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 800;
    letter-spacing: -0.5px;
}

/* Custom Badges */
.badge {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 0.85rem;
    font-weight: 600;
    margin-right: 8px;
}
.badge-purple {
    background: rgba(168, 85, 247, 0.15);
    color: #c084fc;
    border: 1px solid rgba(168, 85, 247, 0.3);
}
.badge-blue {
    background: rgba(59, 130, 246, 0.15);
    color: #60a5fa;
    border: 1px solid rgba(59, 130, 246, 0.3);
}

/* Streamlit Button Overrides */
div.stButton > button:first-child {
    background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%);
    color: #ffffff;
    font-weight: 600;
    border: none;
    border-radius: 12px;
    padding: 12px 24px;
    transition: all 0.3s ease;
    box-shadow: 0 4px 14px 0 rgba(99, 102, 241, 0.39);
    width: 100%;
}

div.stButton > button:first-child:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px 0 rgba(99, 102, 241, 0.55);
    background: linear-gradient(135deg, #4f46e5 0%, #4338ca 100%);
}

div.stDownloadButton > button:first-child {
    background: linear-gradient(135deg, #10b981 0%, #059669 100%);
    color: #ffffff;
    font-weight: 600;
    border: none;
    border-radius: 12px;
    padding: 14px 28px;
    transition: all 0.3s ease;
    box-shadow: 0 4px 14px 0 rgba(16, 185, 129, 0.39);
    width: 100%;
}

div.stDownloadButton > button:first-child:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px 0 rgba(16, 185, 129, 0.55);
}

/* Hide Streamlit Header & Footer elements for clean app feel */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# Helper Functions
def format_duration(seconds: int) -> str:
    if not seconds:
        return "N/A"
    m, s = divmod(seconds, 60)
    h, m = divmod(m, 60)
    if h > 0:
        return f"{h}h {m}m {s}s"
    return f"{m}m {s}s"

def format_views(views: int) -> str:
    if not views:
        return "N/A"
    if views >= 1_000_000:
        return f"{views / 1_000_000:.1f}M"
    if views >= 1_000:
        return f"{views / 1_000:.1f}K"
CLIENT_FALLBACKS = [
    ['player_client=ios,android'],
    ['player_client=mweb,android'],
    ['player_client=android'],
    ['player_client=web,mweb'],
    ['player_client=tv_embedded']
]

def extract_video_info(url: str):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9',
    }
    
    last_error = None
    for client_args in CLIENT_FALLBACKS:
        ydl_opts = {
            'skip_download': True,
            'extract_flat': False,
            'quiet': True,
            'no_warnings': True,
            'nocheckcertificate': True,
            'geo_bypass': True,
            'http_headers': headers,
            'referer': 'https://www.youtube.com/',
            'extractor_args': {'youtube': client_args},
        }
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                if info:
                    return info
        except Exception as e:
            last_error = e
            continue
            
    if last_error:
        raise last_error
    raise ValueError("Could not extract video metadata.")

st.markdown("""
<div style="text-align: center; padding: 10px 0 25px 0;">
    <h1 class="gradient-header" style="font-size: 3rem; margin-bottom: 8px;">⚡ TubeFetch AI</h1>
    <p style="color: #94a3b8; font-size: 1.1rem;">High-Fidelity Video & Lossless Audio Downloader powered by yt-dlp & Streamlit</p>
</div>
""", unsafe_allow_html=True)

# Session State Initialization for metadata
if "video_info" not in st.session_state:
    st.session_state.video_info = None
if "downloaded_filepath" not in st.session_state:
    st.session_state.downloaded_filepath = None
if "downloaded_filename" not in st.session_state:
    st.session_state.downloaded_filename = None

# Main Application Layout
col_main, col_side = st.columns([2.2, 1], gap="large")

with col_main:
    with st.container(border=True):
        st.subheader("🎯 Paste Video URL")
        
        url_input = st.text_input(
            "YouTube Video or Shorts URL",
            placeholder="https://www.youtube.com/watch?v=...",
            label_visibility="collapsed"
        )
        
        fetch_clicked = st.button("🔍 Fetch Video Details")

    if fetch_clicked and url_input:
        with st.spinner("Extracting video metadata..."):
            try:
                info = extract_video_info(url_input)
                st.session_state.video_info = info
                st.session_state.downloaded_filepath = None
                st.session_state.downloaded_filename = None
                st.success("Metadata loaded successfully!")
            except Exception as e:
                st.error(f"Failed to fetch video info: {str(e)}")
                st.session_state.video_info = None

    # Render Preview & Options if video info exists
    if st.session_state.video_info:
        info = st.session_state.video_info
        
        with st.container(border=True):
            c_thumb, c_meta = st.columns([1, 1.5], gap="medium")
            
            with c_thumb:
                thumbnail = info.get('thumbnail') or (info.get('thumbnails')[-1]['url'] if info.get('thumbnails') else None)
                if thumbnail:
                    st.image(thumbnail, use_container_width=True)
                    
            with c_meta:
                st.markdown(f"### {info.get('title', 'Unknown Title')}")
                st.markdown(f"**Channel:** `{info.get('uploader', 'Unknown')}`")
                
                dur = format_duration(int(info.get('duration', 0)))
                views = format_views(int(info.get('view_count', 0)))
                
                st.markdown(f"""
                <div style="margin-top: 10px;">
                    <span class="badge badge-purple">⏱️ {dur}</span>
                    <span class="badge badge-blue">👁️ {views} views</span>
                </div>
                """, unsafe_allow_html=True)
                
            st.markdown("<hr style='border-color: rgba(255,255,255,0.1); margin: 20px 0;'>", unsafe_allow_html=True)
            
            st.subheader("⚙️ Download Options")
            
            opt_col1, opt_col2 = st.columns(2)
            
            with opt_col1:
                download_type = st.radio(
                    "Format Category",
                    options=["Video + Audio", "Audio Only"],
                    horizontal=True
                )
                
            with opt_col2:
                if download_type == "Video + Audio":
                    quality_option = st.selectbox(
                        "Target Resolution",
                        options=["Best Available", "2160p (4K)", "1440p (2K)", "1080p (Full HD)", "720p (HD)", "480p", "360p"]
                    )
                    audio_format = None
                else:
                    quality_option = None
                    audio_format = st.selectbox(
                        "Audio Format",
                        options=["mp3", "flac", "m4a", "wav", "aac"]
                    )
                    
            start_download = st.button("🚀 Start Processing & Download")
        
        if start_download:
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            temp_dir = tempfile.mkdtemp()
            out_template = os.path.join(temp_dir, "%(title)s.%(ext)s")
            
            def my_hook(d):
                if d['status'] == 'downloading':
                    p_str = d.get('_percent_str', '0%')
                    p_clean = re.sub(r'\x1b\[[0-9;]*m', '', p_str).strip()
                    try:
                        p_val = float(p_clean.replace('%', '')) / 100.0
                        progress_bar.progress(min(max(p_val, 0.0), 1.0))
                    except ValueError:
                        pass
                    
                    speed = d.get('_speed_str', 'N/A')
                    eta = d.get('_eta_str', 'N/A')
                    status_text.markdown(f"⏳ **Downloading:** `{p_clean}` | Speed: `{speed}` | ETA: `{eta}`")
                elif d['status'] == 'finished':
                    progress_bar.progress(1.0)
                    status_text.markdown("⚡ **Processing and merging formats with ffmpeg...**")

            ydl_dl_opts = {
                'outtmpl': out_template,
                'progress_hooks': [my_hook],
                'quiet': True,
                'no_warnings': True,
                'nocheckcertificate': True,
                'extractor_args': {'youtube': ['client=ANDROID,IOS']},
            }
            
            if download_type == "Audio Only":
                ydl_dl_opts['format'] = 'bestaudio/best'
                ydl_dl_opts['postprocessors'] = [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': audio_format,
                    'preferredquality': '192',
                }]
            else:
                res_map = {
                    "2160p (4K)": "2160",
                    "1440p (2K)": "1440",
                    "1080p (Full HD)": "1080",
                    "720p (HD)": "720",
                    "480p": "480",
                    "360p": "360"
                }
                if quality_option in res_map:
                    h = res_map[quality_option]
                    ydl_dl_opts['format'] = f"bestvideo[height<={h}]+bestaudio/best[height<={h}]/best"
                else:
                    ydl_dl_opts['format'] = 'bestvideo+bestaudio/best'
                ydl_dl_opts['merge_output_format'] = 'mp4'

            download_success = False
            last_dl_error = None
            
            for client_args in CLIENT_FALLBACKS:
                ydl_dl_opts['extractor_args'] = {'youtube': client_args}
                ydl_dl_opts['geo_bypass'] = True
                ydl_dl_opts['nocheckcertificate'] = True
                ydl_dl_opts['http_headers'] = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36',
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                    'Accept-Language': 'en-US,en;q=0.9',
                }
                try:
                    with yt_dlp.YoutubeDL(ydl_dl_opts) as ydl:
                        ydl.download([url_input])
                    download_success = True
                    break
                except Exception as e:
                    last_dl_error = e
                    if "403" in str(e) or "Forbidden" in str(e):
                        continue
                    else:
                        break
            
            if download_success:
                # Find downloaded file
                downloaded_files = os.listdir(temp_dir)
                if downloaded_files:
                    target_path = os.path.join(temp_dir, downloaded_files[0])
                    st.session_state.downloaded_filepath = target_path
                    st.session_state.downloaded_filename = downloaded_files[0]
                    status_text.markdown("✅ **Processing Complete!**")
                else:
                    st.error("Downloaded file could not be found.")
            else:
                st.error(f"Download failed: {str(last_dl_error)}")


        if st.session_state.downloaded_filepath and os.path.exists(st.session_state.downloaded_filepath):
            with st.container(border=True):
                st.success(f"🎉 Ready to save: **{st.session_state.downloaded_filename}**")
                with open(st.session_state.downloaded_filepath, "rb") as f_stream:
                    st.download_button(
                        label=f"💾 Save {st.session_state.downloaded_filename} to Local Computer",
                        data=f_stream,
                        file_name=st.session_state.downloaded_filename,
                        mime="video/mp4" if st.session_state.downloaded_filename.endswith(".mp4") else "audio/mpeg"
                    )


with col_side:
    with st.container(border=True):
        st.markdown("### 💡 TubeFetch Features")
        st.markdown("""
        - 💎 **High Resolution**: Up to 4K video streams with audio merging.
        - 🎵 **Lossless Audio**: Extract MP3, FLAC, M4A, WAV, or AAC.
        - 🎬 **Shorts Support**: Works with standard videos, Shorts, & live streams.
        - ⚡ **FFmpeg Powered**: High-quality audio/video multiplexing.
        """)
    
    with st.container(border=True):
        st.markdown("### ☁️ Cloud Deploy Status")
        st.markdown("""
        - **UI**: Streamlit Community Cloud
        - **System Depts**: `ffmpeg` (via `packages.txt`)
        - **Python Depts**: `yt-dlp`, `streamlit`
        """)
