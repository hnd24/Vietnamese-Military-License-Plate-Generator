from PIL import Image, ImageFont, ImageDraw
import numpy as np 
import os

# --- HÀM VẼ BIỂN DÀI (1 DÒNG) ---
def generate_1lines_image(template, bg):
    # 1. Giảm cỡ chữ xuống 85 để có khoảng hở trên dưới đẹp hơn
    font_size = 85 
    try:
        font = ImageFont.truetype("MyFont-Regular_ver3.otf", font_size)
    except:
        font = ImageFont.load_default()
        print("⚠️ Cảnh báo: Không tìm thấy font, dùng font mặc định.")

    if isinstance(bg, str):
        if not os.path.exists(bg): raise ValueError(f"Missing bg: {bg}")
        im = Image.open(bg)
    else:
        im = bg

    # Resize chuẩn biển dài
    im = im.resize((450, 110))
        
    width, height = im.size
    draw = ImageDraw.Draw(im)
    
    # Tính kích thước chữ
    try:
        # Pillow mới
        left, top, right, bottom = font.getbbox(template)
        text_width = right - left
        text_height = bottom - top
        # Offset Y để vẽ đúng vị trí (vì getbbox tính từ baseline)
        y_offset = top 
    except AttributeError:
        # Pillow cũ
        text_width, text_height = font.getsize(template)
        y_offset = 0

    textX = int((width - text_width) / 2)
    
    # --- SỬA LỖI CANH GIỮA ---
    # Logic cũ: textY = ... - 10 (Đẩy lên quá cao)
    # Logic mới: Tính toán vị trí trung tâm chuẩn xác hơn
    # Nếu dùng getbbox, ta cần trừ đi y_offset để nó vẽ đúng vào giữa
    
    center_y = int((height - text_height) / 2)
    textY = center_y - y_offset

    # Mẹo: Nếu vẫn thấy hơi lệch, bạn có thể cộng/trừ thêm 1-2px ở đây
    # textY += 2 

    # --- ĐOẠN CODE FILL MÀU ---
    # 1. Màu chữ chính: TRẮNG
    fill = (255, 255, 255) 
    
    draw.text((textX, textY), template, font=font, fill=fill)
    return im, (text_width, text_height)

# --- HÀM VẼ BIỂN VUÔNG (2 DÒNG) ---
def generate_2lines_images(template, bg, margin = 10, size = (480, 400)):
    # Giảm nhẹ font biển vuông
    font_size = 150 
    try:
        font = ImageFont.truetype("MyFont-Regular_ver3.otf", font_size)
    except:
        font = ImageFont.load_default()

    if isinstance(bg, str):
        if not os.path.exists(bg): raise ValueError(f"Missing bg: {bg}")
        im = Image.open(bg)
    else:
        im = bg
        
    im = im.resize(size)
    width, height = im.size
    draw = ImageDraw.Draw(im)
    
    line_1, line_2 = template.split('/')

    # Tính kích thước dòng 1
    try:
        l, t, r, b = font.getbbox(line_1)
        w1, h1 = r - l, b - t
        y_off1 = t
    except AttributeError:
        w1, h1 = font.getsize(line_1)
        y_off1 = 0

    textX1 = int((width - w1) / 2)
    # Căn giữa nửa trên
    textY1 = int((height/2 - h1) / 2) + margin - y_off1
    
    # Tính kích thước dòng 2
    try:
        l, t, r, b = font.getbbox(line_2)
        w2, h2 = r - l, b - t
        y_off2 = t
    except AttributeError:
        w2, h2 = font.getsize(line_2)
        y_off2 = 0

    textX2 = int((width - w2) / 2)
    # Căn giữa nửa dưới
    textY2 = int(height/2 + (height/2 - h2) / 2) - margin/2 - y_off2
    

    # --- ĐOẠN CODE FILL MÀU ---
    # Màu trắng tuyệt đối (R, G, B) = (255, 255, 255)
    fill = (255, 255, 255)

    # 2. Màu bóng đổ: ĐEN (hoặc xám đậm) để nổi trên nền đỏ
    shadow_color = (30, 30, 30)
    
    # Vẽ bóng
    draw.text((textX1 + 3, textY1 + 3), line_1, font=font, fill=shadow_color)
    draw.text((textX2 + 3, textY2 + 3), line_2, font=font, fill=shadow_color)
    
    # Vẽ chữ
    draw.text((textX1, textY1), line_1, font=font, fill=fill)
    draw.text((textX2, textY2), line_2, font=font, fill=fill)

    return im, ((w1, h1), (w2, h2))