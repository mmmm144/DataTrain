import os
import re
import fitz
import json
import glob
import subprocess
from tqdm import tqdm
from pydub import AudioSegment
from underthesea import sent_tokenize

# =========================
# CONFIG
# =========================
OUTPUT_DIR = "dataset"

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(f"{OUTPUT_DIR}/wavs", exist_ok=True)

# =========================
# 0. FIND FILES
# =========================
def find_files():
    pdfs = glob.glob("*.pdf")
    mp3s = glob.glob("*.mp3")
    
    if not pdfs:
        raise FileNotFoundError("Không tìm thấy file PDF nào trong thư mục hiện tại.")
    if not mp3s:
        raise FileNotFoundError("Không tìm thấy file MP3 nào trong thư mục hiện tại.")
        
    return pdfs[0], mp3s[0]

# =========================
# 1. EXTRACT PDF
# =========================
def extract_text(pdf_path):
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    return text


# =========================
# 2. REMOVE NON-STORY
# =========================
def remove_non_story(text):
    keywords = [
        "Giới thiệu",
        "Mục lục",
        "CHÚ Ý",
        "Ebook",
        "Beta",
        "Dịch giả"
    ]
    for kw in keywords:
        if kw in text:
            text = text.split(kw, 1)[-1]
    return text


# =========================
# 3. CLEAN TEXT
# =========================
def clean_text(text):
    text = re.sub(r'https?://\S+', '', text)
    text = re.sub(r'thuviensach.vn', '', text, flags=re.IGNORECASE)

    text = re.sub(r'[♥~•]', ' ', text)
    text = re.sub(r'\(.*?\)', '', text)

    text = text.replace('\n', ' ')
    text = re.sub(r'\s+', ' ', text)

    return text.strip()


# =========================
# 4. NORMALIZE TEXT
# =========================
def normalize_text(text):
    text = text.lower()

    replacements = {
        "tp.": "thành phố",
        "hcm": "hồ chí minh",
        "usa": "u ét ét a"
    }

    for k, v in replacements.items():
        text = text.replace(k, v)

    return text


# =========================
# 5. SPLIT SENTENCES
# =========================
def split_sentences(text):
    raw_sentences = sent_tokenize(text)
    sentences = []

    for s in raw_sentences:
        s = s.strip()

        if len(s) < 10:
            continue

        if len(re.findall(r'\d', s)) > 3:
            continue

        # split câu dài
        if len(s.split()) > 25:
            parts = re.split(r',|;| và ', s)
            for p in parts:
                if 5 < len(p.split()) < 25:
                    sentences.append(p.strip())
        else:
            sentences.append(s)

    return sentences


# =========================
# 6. MP3 → WAV (using ffmpeg)
# =========================
def convert_audio(mp3_path):
    wav_path = f"{OUTPUT_DIR}/full.wav"
    if os.path.exists(wav_path):
        print(f"  -> File {wav_path} đã tồn tại, bỏ qua bước này.")
        return wav_path

    cmd = [
        "ffmpeg", "-y", "-i", mp3_path,
        "-ac", "1", "-ar", "22050", "-c:a", "pcm_s16le",
        wav_path
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return wav_path


# =========================
# 7. TRIM SILENCE (using ffmpeg)
# =========================
def trim_audio(wav_path):
    out = f"{OUTPUT_DIR}/clean.wav"
    if os.path.exists(out):
        print(f"  -> File {out} đã tồn tại, bỏ qua bước này.")
        return out

    cmd = [
        "ffmpeg", "-y", "-i", wav_path,
        "-af", "silenceremove=stop_periods=-1:stop_duration=0.3:stop_threshold=-35dB",
        "-c:a", "pcm_s16le",
        out
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return out


# =========================
# 8. SAVE TEXT
# =========================
def save_sentences(sentences):
    txt_path = f"{OUTPUT_DIR}/text.txt"
    with open(txt_path, "w") as f:
        for s in sentences:
            f.write(s + "\n")
    return txt_path


# =========================
# 9. ALIGN (AENEAS)
# =========================
def run_alignment(wav_path, txt_path):
    sync_map_path = f"{OUTPUT_DIR}/sync_map.json"
    if os.path.exists(sync_map_path):
        print(f"  -> File {sync_map_path} đã tồn tại, bỏ qua bước này.")
        return sync_map_path

    # Sử dụng venv python
    python_cmd = "./venv/bin/python" if os.path.exists("./venv/bin/python") else "python"
    
    cmd = [
        python_cmd, "-m", "aeneas.tools.execute_task",
        wav_path, txt_path,
        "task_language=vie|is_text_type=plain|os_task_file_format=json|task_adjust_boundary_algorithm=percent|task_adjust_boundary_percent_value=50",
        sync_map_path
    ]
    
    subprocess.run(cmd, check=True)
    return sync_map_path


# =========================
# 10. CUT AUDIO
# =========================
def cut_audio(sync_map_path, wav_path):
    # Khâu này vẫn dùng pydub được vì pydub đọc WAV không tốn quá nhiều RAM như decode MP3
    # Mặc dù WAV của 10 tiếng là 1.5GB, nhưng máy 24GB RAM sẽ thoải mái.
    audio = AudioSegment.from_wav(wav_path)

    with open(sync_map_path) as f:
        data = json.load(f)

    metadata = []

    for i, frag in enumerate(tqdm(data["fragments"])):
        start = float(frag["begin"]) * 1000
        end = float(frag["end"]) * 1000

        chunk = audio[start:end]

        # filter duration
        if len(chunk) < 2000 or len(chunk) > 12000:
            continue

        filename = f"{i:05d}.wav"
        path = f"{OUTPUT_DIR}/wavs/{filename}"

        chunk.export(path, format="wav")

        text = frag["lines"][0]
        metadata.append(f"{filename}|{text}")

    return metadata


# =========================
# 11. SAVE METADATA
# =========================
def save_metadata(metadata):
    with open(f"{OUTPUT_DIR}/metadata.csv", "w") as f:
        for line in metadata:
            f.write(line + "\n")


# =========================
# MAIN
# =========================
if __name__ == "__main__":
    print("Auto-detecting files...")
    pdf_path, mp3_path = find_files()
    print(f"  -> Found PDF: {pdf_path}")
    print(f"  -> Found MP3: {mp3_path}")

    print("\nExtracting PDF...")
    text = extract_text(pdf_path)

    print("Removing non-story...")
    text = remove_non_story(text)

    print("Cleaning text...")
    text = clean_text(text)

    print("Normalizing...")
    text = normalize_text(text)

    print("Splitting sentences...")
    sentences = split_sentences(text)
    print(f"  -> Total sentences: {len(sentences)}")

    print("\nConverting MP3 to WAV (ffmpeg)...")
    wav = convert_audio(mp3_path)

    print("Trimming silence (ffmpeg)...")
    clean_wav = trim_audio(wav)

    print("Saving text...")
    txt = save_sentences(sentences)

    print("\nRunning alignment (aeneas)...")
    print("  -> (This may take a VERY LONG time for 10-hour audio and use a lot of memory)")
    sync = run_alignment(clean_wav, txt)

    print("\nCutting audio...")
    metadata = cut_audio(sync, clean_wav)

    print("Saving metadata...")
    save_metadata(metadata)

    print("\nDONE ✅ Dataset ready!")