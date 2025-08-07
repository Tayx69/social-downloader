import os
import sys
import time
import platform
import yt_dlp
import shutil  # untuk cek ffmpeg di path

# ─────── UI Awal ───────

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def animate_text(text, delay=0.03):
    for char in text:
        print(char, end='', flush=True)
        time.sleep(delay)
    print()

def show_ui():
    clear()

    print("╭" + "─" * 29 + "╮")
    print("│" + "  📦 Social Downloader   " + "│")
    print("╰" + "─" * 29 + "╯\n")

    print("╭───────────────╮")
    print("│ 1. MP3        │")
    print("│ 2. MP4        │")
    print("╰───────────────╯")
    choice = input("Pilih format (1/2): ").strip()
    print()

    if choice not in ["1", "2"]:
        animate_text("Pilihan tidak valid.", 0.01)
        sys.exit()

    animate_text(f"Format dipilih: {'MP3' if choice == '1' else 'MP4'}", 0.01)
    return choice

# ─────── Validasi FFMPEG ───────

def get_ffmpeg_path():
    if platform.system() == 'Windows':
        tools_path = os.path.abspath('tools')
        ffmpeg_path = os.path.join(tools_path, 'ffmpeg.exe')
        ffprobe_path = os.path.join(tools_path, 'ffprobe.exe')

        if not os.path.exists(ffmpeg_path):
            print("❌ 'ffmpeg.exe' tidak ditemukan di folder tools/")
            sys.exit()
        if not os.path.exists(ffprobe_path):
            print("⚠️ 'ffprobe.exe' tidak ditemukan. Metadata tidak akan lengkap.\n")

        os.environ['PATH'] += os.pathsep + tools_path
        return ffmpeg_path

    else:  # Linux / Termux
        if not shutil.which("ffmpeg"):
            print("❌ 'ffmpeg' tidak ditemukan. Install dulu: pkg install ffmpeg")
            sys.exit()
        if not shutil.which("ffprobe"):
            print("⚠️ 'ffprobe' tidak ditemukan. Metadata tidak akan lengkap.\n")
        return "ffmpeg"

# ─────── Hook untuk Progress Detail ───────

def hook_progress(d):
    if d['status'] == 'downloading':
        percent = d.get('_percent_str', '0%')
        total = d.get('_total_bytes_str', '???')
        speed = d.get('_speed_str', '???')
        eta = d.get('_eta_str', '???')
        print(f"\r📥 {percent} | {speed} | ETA {eta}", end='', flush=True)
    elif d['status'] == 'finished':
        print("\n✅ Download selesai, memproses file...\n")

# ─────── Proses Download ───────
def download(choice):
    os.makedirs('download', exist_ok=True)
    ffmpeg_path = get_ffmpeg_path()
    url = input("Masukkan URL: ").strip()
    print()

    if choice == "1":
        format_type = "bestaudio"
        postprocessors = [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }]
        ext = "mp3"
    else:
        format_type = "bestvideo+bestaudio"
        postprocessors = [{
            'key': 'FFmpegVideoConvertor',
            'preferedformat': 'mp4',
        }]
        ext = "mp4"

    ydl_opts = {
        'format': format_type,
        'outtmpl': f'download/%(title).50s.%(ext)s',
        'postprocessors': postprocessors,
        'ffmpeg_location': ffmpeg_path,
        'quiet': True,
        'progress_hooks': [hook_progress],
        'no_warnings': True,
    }

    try:
        print("📥 Memulai proses download...\n")
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        print("✅ File berhasil diunduh di folder 'donwload/'")
    except Exception as e:
        print(f"❌ Terjadi kesalahan: {str(e)}")

# ─────── Main ───────

if __name__ == "__main__":
    user_choice = show_ui()
    download(user_choice)
