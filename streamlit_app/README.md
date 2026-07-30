# TubeFetch AI - Streamlit Variant

A standalone, 100% free deployable Streamlit variant of **TubeFetch AI**. Recreates the core glassmorphism dark UI theme, video metadata extraction, quality selectors, and `yt-dlp` / `ffmpeg` download engine in a single Python application.

---

## 📁 Directory Structure

```
streamlit_app/
├── .streamlit/
│   └── config.toml      # Custom dark theme configuration
├── app.py               # Main Streamlit application
├── packages.txt         # System dependencies (installs ffmpeg on Streamlit Cloud)
├── requirements.txt     # Python dependencies (streamlit, yt-dlp)
└── README.md            # Deployment guide
```

---

## 💻 Local Testing

1. Navigate to the `streamlit_app` directory:
   ```bash
   cd streamlit_app
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   *(Ensure `ffmpeg` is installed on your local machine and available in your system PATH)*.

3. Run the Streamlit app:
   ```bash
   streamlit run app.py
   ```

4. Open `http://localhost:8501` in your browser.

---

## ☁️ How to Deploy to Streamlit Community Cloud (100% FREE)

1. Push your repository to **GitHub**.
2. Go to [share.streamlit.io](https://share.streamlit.io/) and log in with your GitHub account.
3. Click **New app**.
4. Configure deployment settings:
   - **Repository**: Select your `TubeFetch-Ai` repository.
   - **Branch**: `main` (or your active branch).
   - **Main file path**: `streamlit_app/app.py`
5. Click **Deploy!**

Streamlit Community Cloud will automatically read `packages.txt` to install `ffmpeg` and `requirements.txt` to install `yt-dlp` and `streamlit`.

---

## ⚡ Key Features

- **Dark Glassmorphism Design**: Custom CSS replicating TubeFetch AI styling.
- **Auto Format Selection**: Download 4K, 2K, 1080p, 720p, 480p, or 360p MP4.
- **Audio Extraction**: Lossless & high-bitrate conversion to MP3, FLAC, M4A, WAV, AAC.
- **Real-time Download Hooks**: Progress bar, speed, and ETA feedback.
