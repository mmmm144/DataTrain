import os
import subprocess
import math

def split_chapters_to_corpus(chapters_dir="Chapters", output_dir="corpus", chunk_min=1):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Lấy danh sách các file .wav trong thư mục Chapters
    wav_files = sorted([f for f in os.listdir(chapters_dir) if f.endswith(".wav")])

    for wav_name in wav_files:
        chapter_id = wav_name.replace(".wav", "")
        wav_path = os.path.join(chapters_dir, wav_name)
        txt_path = os.path.join(chapters_dir, f"{chapter_id}.txt")

        if not os.path.exists(txt_path):
            print(f"⚠️ Thiếu file text cho {wav_name}, bỏ qua.")
            continue

        print(f"📦 Đang xử lý: {chapter_id}")

        # 1. Lấy thời lượng chương
        cmd_dur = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", wav_path]
        duration = float(subprocess.run(cmd_dur, capture_output=True, text=True).stdout)
        
        chunk_sec = chunk_min * 60
        num_chunks = math.ceil(duration / chunk_sec)

        # 2. Đọc nội dung text của chương
        with open(txt_path, "r", encoding="utf-8") as f:
            sentences = [l.strip() for l in f.readlines() if l.strip()]
        
        sents_per_chunk = len(sentences) // num_chunks

        # 3. Cắt nhỏ bằng FFmpeg
        for i in range(num_chunks):
            start_time = i * chunk_sec
            file_id = f"{chapter_id}_part_{i+1:02d}"
            
            # Cắt Audio
            out_wav = os.path.join(output_dir, f"{file_id}.wav")
            subprocess.run([
                "ffmpeg", "-y", "-ss", str(start_time), "-t", str(chunk_sec),
                "-i", wav_path, "-ac", "1", "-ar", "22050", out_wav
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

            # Cắt Text tương ứng
            s_start = i * sents_per_chunk
            s_end = (i + 1) * sents_per_chunk if i != num_chunks - 1 else len(sentences)
            chunk_text = " ".join(sentences[s_start:s_end])
            
            with open(os.path.join(output_dir, f"{file_id}.lab"), "w", encoding="utf-8") as f_lab:
                f_lab.write(chunk_text)

    print(f"✅ Đã chuẩn bị xong thư mục '{output_dir}' cho MFA.")

if __name__ == "__main__":
    split_chapters_to_corpus()