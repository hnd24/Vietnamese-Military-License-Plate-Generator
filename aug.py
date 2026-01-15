import random
from PIL import Image 
import cv2
import numpy as np

def augmention(img):
    # Xoay nhẹ ảnh để tạo độ tự nhiên (-5 đến 5 độ)
    rotate_angle = random.randint(-5, 5)
    if random.random() > 0.7:
        img = img.rotate(rotate_angle)

    # Làm mờ ngẫu nhiên (Gaussian Blur) để giống ảnh chụp thực tế
    if random.random() > 0.4:
        img = np.array(img)
        img = cv2.GaussianBlur(img, (5, 5), 0)
        img = Image.fromarray(img)

    return img