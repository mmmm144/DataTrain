import re
import os
from vietnam_number import n2w

def text_normalize_numbers(input_path, output_path=None):
    """
    Dò tìm tất cả các cụm số trong file text và chuyển thành chữ tiếng Việt.
    """
    if not os.path.exists(input_path):
        print(f"❌ Không tìm thấy file: {input_path}")
        return

    # Đọc nội dung file
    with open(input_path, "r", encoding="utf-8") as f:
        content = f.read()

    print(f"🚀 Đang dò tìm và chuyển đổi số trong: {input_path}")

    def replace_with_words(match):
        num_str = match.group()
        try:
            # n2w chuyển "21" -> "hai mươi mốt"
            return n2w(num_str)
        except Exception:
            # Nếu lỗi (số quá lớn hoặc định dạng lạ), giữ nguyên
            return num_str

    # Regex: \b\d+\b tìm các cụm số nguyên đứng độc lập
    # Nếu bạn muốn xử lý cả số thập phân (vd: 3.5), dùng: r'\b\d+[\.,]\d+\b|\b\d+\b'
    normalized_content = re.sub(r'\b\d+\b', replace_with_words, content)

    # Nếu không chỉ định output, ghi đè lên file cũ hoặc tạo file mới
    if output_path is None:
        output_path = input_path.replace(".txt", "_normalized.txt")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(normalized_content)

    print(f"✅ Hoàn tất! File đã lưu tại: {output_path}")

if __name__ == "__main__":
    # Thay tên file tương ứng của bạn
    input_file = "format_text.txt" 
    text_normalize_numbers(input_file)