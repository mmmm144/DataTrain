import os
import whisper
import torch
from pydub import AudioSegment
from tqdm import tqdm

def process_all_chapters(chapters_dir="Chapters", output_folder="dataset_final"):
    # 1. Khởi tạo
    os.makedirs(f"{output_folder}/wavs", exist_ok=True)
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    print(f"📡 Device: {device.upper()} | Thư mục đầu vào: {chapters_dir}")

    # 2. Load Model Whisper (Dùng 'medium' cho chính xác vì file chương đã ngắn)
    model = whisper.load_model("medium", device=device)

    # 3. Lấy danh sách file audio trong folder Chapters
    wav_files = sorted([f for f in os.listdir(chapters_dir) if f.endswith(".wav")])
    
    all_metadata = []

    for wav_name in wav_files:
        chapter_path = os.path.join(chapters_dir, wav_name)
        chapter_id = wav_name.replace(".wav", "")
        
        print(f"\n🎧 Đang xử lý {chapter_id}...")
        
        # Transcribe từng chương
        result = model.transcribe(chapter_path, language="vi")
        
        # Load audio chương đó
        audio = AudioSegment.from_file(chapter_path)
        audio = audio.set_frame_rate(22050).set_channels(1)

        # Cắt nhỏ theo segment của Whisper
        for j, segment in enumerate(tqdm(result['segments'], desc=f"Cắt {chapter_id}")):
            start_ms = int(segment['start'] * 1000)
            end_ms = int(segment['end'] * 1000)
            text = segment['text'].strip()

            duration = end_ms - start_ms
            # Lọc tiêu chuẩn XTTSv2 (2s - 12s)
            if 2000 <= duration <= 12000 and len(text) > 5:
                file_name = f"{chapter_id}_{j:03d}.wav"
                out_path = f"{output_folder}/wavs/{file_name}"
                
                chunk = audio[start_ms:end_ms]
                chunk.export(out_path, format="wav")
                
                all_metadata.append(f"wavs/{file_name}|{text}")

    # 4. Xuất file metadata tổng cho tất cả các chương
    with open(f"{output_folder}/metadata.csv", "w", encoding="utf-8") as f:
        for line in all_metadata:
            f.write(line + "\n")

    print(f"\n✅ XONG RỒI!")
    print(f"📊 Tổng cộng thu được: {len(all_metadata)} câu từ {len(wav_files)} chương.")
    print(f"📂 Dataset của bạn đã sẵn sàng tại: {os.path.abspath(output_folder)}")

if __name__ == "__main__":
    # Đảm bảo bạn có thư mục "Chapters" chứa các file .wav
    process_all_chapters("chapters")