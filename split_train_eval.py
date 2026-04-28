import os
import random

def finalize_everything(input_path, output_dir, speaker_name="Speaker_01", eval_ratio=0.02):
    if not os.path.exists(input_path):
        print(f"❌ Không tìm thấy file gốc tại: {input_path}")
        return

    print("🛠️ Đang đọc và dọn dẹp dữ liệu...")
    with open(input_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    clean_data = []
    for line in lines:
        parts = line.strip().split('|')
        
        # 1. Bỏ dòng Header (nếu có)
        if not parts or parts[0].lower() == "audio_file" or parts[0].lower() == "file":
            continue
            
        # 2. Xử lý logic lấy 3 cột chuẩn
        # Format hiện tại của bạn: [path] | [text] | [@Phi] | [Speaker_01]
        # Chúng ta chỉ lấy: [path] | [text] | [Speaker_01]
        if len(parts) >= 2:
            wav_path = parts[0]
            text = parts[1]
            # Luôn ép cột cuối là tên Speaker bạn muốn
            clean_data.append(f"{wav_path}|{text}|{speaker_name}\n")

    # 3. Trộn ngẫu nhiên để model không học vẹt theo thứ tự chương
    random.shuffle(clean_data)

    # 4. Chia tập Train và Eval
    num_eval = int(len(clean_data) * eval_ratio)
    # Đảm bảo có ít nhất 1 file cho eval nếu dataset quá nhỏ
    if num_eval == 0 and len(clean_data) > 0:
        num_eval = 1
        
    eval_set = clean_data[:num_eval]
    train_set = clean_data[num_eval:]

    # 5. Ghi file
    os.makedirs(output_dir, exist_ok=True)
    
    with open(os.path.join(output_dir, 'train.csv'), 'w', encoding='utf-8') as f:
        f.writelines(train_set)
        
    with open(os.path.join(output_dir, 'eval.csv'), 'w', encoding='utf-8') as f:
        f.writelines(eval_set)

    print("-" * 30)
    print(f"✅ XỬ LÝ THÀNH CÔNG!")
    print(f"📂 Thư mục xuất: {os.path.abspath(output_dir)}")
    print(f"📝 Tổng số câu: {len(clean_data)}")
    print(f"🏋️ Train: {len(train_set)} câu")
    print(f"🧪 Eval: {len(eval_set)} câu")
    print("-" * 30)
    print("Dòng mẫu trong file train.csv:")
    if train_set: print(train_set[0].strip())

if __name__ == "__main__":
    # ĐƯỜNG DẪN: Thay đổi nếu file metadata của bạn nằm chỗ khác
    INPUT_FILE = 'dataset_final/metadata.csv' 
    OUTPUT_FOLDER = 'dataset_final'
    
    finalize_everything(INPUT_FILE, OUTPUT_FOLDER)