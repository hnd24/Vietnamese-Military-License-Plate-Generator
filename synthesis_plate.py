import cv2
import glob
import os
import random
from PIL import ImageFont, ImageDraw, Image
import numpy as np
import progressbar
import math
from generate_image import *
from utils import *
from aug import augmention

# --- CẤU HÌNH ---
FONT_SIZE_1_LINE = 95
FONT_SIZE_2_LINE = 160

available_number = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9']
available_char = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K', 'L', 'M', 'N', 'O', 'P', 'Q', 'R', 'S', 'T', 'U', 'V', 'W', 'X', 'Y', 'Z']
available_all = available_number + available_char

# Template biển đỏ
available_template = ['CC-NN-NN', 'CC-NNNN', 'CC/NN-NN', 'CC/NNNN']

# Load Background
# DUONG DAN BIEN SO DO
available_square_bg = glob.glob('background/square_red*.jpg')
available_rec_bg = glob.glob('background/rec_red*.jpg')

# Kiểm tra font
font_path = "MyFont-Regular_ver3.otf"
if not os.path.exists(font_path):
    print(f"⚠️ Cảnh báo: Không tìm thấy file font '{font_path}'. Sẽ dùng font mặc định.")

# Load classes
if os.path.exists('classes.txt'):
    data = open('classes.txt', 'r').read().strip().split('\n')
    box_label = {data[i]: i for i in range(len(data))}
else:
    print("❌ LỖI: Thiếu file classes.txt")
    exit()

def sort_boxes(boxes, max_distance=0.3):
    total_numb = len(boxes)
    if total_numb == 0: return []
    line_1 = []
    line_2 = []
    min_y = np.min(boxes[:, 1])
    for i in range(total_numb):
        if math.fabs(boxes[i][1] - min_y) < max_distance:
            line_1.append(boxes[i])
        else:
            line_2.append(boxes[i])
    sorted_line_1 = sorted(line_1, key=lambda x: x[0])
    sorted_line_2 = sorted(line_2, key=lambda x: x[0])
    return sorted_line_1 + sorted_line_2

def segment_and_get_boxes(img, sample, textsize, margin=3):
    total_char = len(sample.replace('.', '').replace('/', '').replace('-', ''))
    if isinstance(textsize[0], tuple):
        tmp = list(textsize).copy()
        textsize = list(tmp[0])
        textsize[0] = textsize[0] + tmp[1][0]
    
    height, width, _ = img.shape
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Otsu Threshold
    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # Masking viền
    thresh[:int(height*0.05), :] = 0
    thresh[int(height*0.95):, :] = 0
    thresh[:, :int(width*0.03)] = 0
    thresh[:, int(width*0.97):] = 0

    contours, _ = cv2.findContours(thresh, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    
    list_box = []
    for cnt in contours:
        x, y, w, h = cv2.boundingRect(cnt)
        if h < height * 0.25 or h > height * 0.95: continue 
        if w < width * 0.02: continue 
        x += random.randint(-margin, 0)
        y += random.randint(-margin, 0)
        w += random.randint(0, 2*margin)
        h += random.randint(0, 2*margin)
        list_box.append([x, y, x+w, y+h])

    if len(list_box) < total_char:
        raise ValueError(f"Thiếu box! Cần {total_char}, tìm thấy {len(list_box)}")

    list_box = nms_fast(np.array(list_box), overlapThresh=0.3)[:total_char]
    
    if len(list_box) < total_char:
         raise ValueError(f"Sau NMS thiếu box! Còn {len(list_box)}")

    list_box = format_boundingbox(np.array(list_box), width, height)
    sorted_list_box = sort_boxes(list_box)
    return sorted_list_box

def generate_sample(template):
    for _ in range(template.count('N')):
        template = template.replace('N', random.choice(available_number), 1)
    for _ in range(template.count('C')):
        template = template.replace('C', random.choice(available_char), 1)
    return template

def generate_plate_wrapper(template):
    if '/' in template:
        if not available_square_bg: raise ValueError("Hết background vuông!")
        bg = random.choice(available_square_bg)
        return generate_2lines_images(template, bg)
    else:
        if not available_rec_bg: raise ValueError("Hết background dài!")
        bg = random.choice(available_rec_bg)
        return generate_1lines_image(template, bg)

def generate_yolo_label(boxes, sample_formated, filename):
    filename_txt = filename.replace('.jpg', '.txt')
    with open(filename_txt, 'w+') as f:
        for i in range(len(boxes)):
            cls_idx = box_label[sample_formated[i]]
            x, y, w, h = boxes[i]
            f.write(f'{cls_idx} {x} {y} {w} {h}\n')

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--numb', default=10, help='Số ảnh')
    parser.add_argument('--output_dir', default='dataset_bien_do', help='Thư mục output')
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)
    
    print(f"--- BẮT ĐẦU SINH {args.numb} ẢNH ---")
    
    success = 0
    # Dùng vòng lặp while để đảm bảo sinh ĐỦ số lượng ảnh thành công
    while success < int(args.numb):
        try:
            template = random.choice(available_template)
            
            # --- LOGIC ĐẶT TÊN MỚI ---
            # Nếu template chứa '/' -> Biển vuông (Square)
            if '/' in template:
                prefix = "sq_red"
            else:
                prefix = "rec_red"
                
            filename = os.path.join(args.output_dir ,f'{prefix}_{success}.jpg')
            
            sample = generate_sample(template)
            
            # Sinh ảnh
            base_img, textsize = generate_plate_wrapper(sample)
            
            # Xử lý box
            boxes = segment_and_get_boxes(np.array(base_img), sample, textsize)
            labels = sample.replace('-', '').replace('.', '').replace('/', '')
            
            generate_yolo_label(boxes, labels, filename)
            base_img.save(filename)
            
            success += 1
            if success % 10 == 0: print(f"Đã tạo {success} ảnh...")
            
        except Exception as e:
            # Nếu lỗi thì bỏ qua, không tăng biến success để vòng lặp chạy tiếp
            pass

    print(f"\n✅ HOÀN THÀNH: Đã tạo đủ {success} ảnh vào folder '{args.output_dir}'.")