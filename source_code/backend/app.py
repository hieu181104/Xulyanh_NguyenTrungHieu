from flask import Flask, request, jsonify
import cv2
import numpy as np
import base64
import os
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# --------------LỌC THÔNG CAO MIỀN KHÔNG GIAN---------------
def high_pass_spatial(img):
    M, N = img.shape
    # mặt nạ lọc
    H = np.array([
        [-1, -1, -1],
        [-1,  9, -1],
        [-1, -1, -1]
    ])
    k = H.shape[0]
    pad = k // 2

    g = np.zeros((M, N), dtype=np.float32)

    for i in range(M):
        for j in range(N):
            tong = 0.0

            for m in range(k):
                for n in range(k):
                    x = i + m - pad
                    y = j + n - pad

                    if 0 <= x < M and 0 <= y < N:
                        tong += img[x, y] * H[m, n]

            g[i, j] = tong

    g = np.clip(g, 0, 255)          #chuẩn hóa g
    return g.astype(np.uint8)

# ----------------LỌC THÔNG CAO MIỀN TẦN SỐ------------------
def high_pass_frequency(img):
    img_float = np.float32(img)
    F = np.fft.fft2(img_float)      # Biến đổi Fourier
    F_shift = np.fft.fftshift(F)    # Dịch phổ về tâm
    
    M, N = img.shape                # Lấy kích thước ảnh
    u0, v0 = M // 2, N // 2
    H = np.zeros((M, N), dtype=np.float32) # Tạo mặt nạ hình tròn (High-Boost Filter)

    D0 = 30    # Bán kính cắt, tăng giá trị này để biên sắc nét hơn
    k0 = 1.0   # Hệ số giữ lại nền (để ảnh không bị tối đen)
    k1 = 1.5   # Hệ số khuếch đại chi tiết

    for u in range(M):
        for v in range(N):
            D = np.sqrt((u - u0)**2 + (v - v0)**2)
            if D > D0:
                H[u, v] = k0 + k1
            else:
                H[u, v] = k0

    G_shift = F_shift * H   # Nhân phổ với bộ lọc
    G = np.fft.ifftshift(G_shift) # Biến đổi ngược
    g = np.fft.ifft2(G)
    g_real = np.real(g) #  Lấy phần thực để lấy lại thông tin ảnh
    
    # CHUẨN HÓA về dải 0-255 để ảnh rõ nét và không bị mất chi tiết 
    g_normalized = np.clip(g_real, 0, 255) 
    
    return g_normalized.astype(np.uint8)

# ---------------API XỬ LÝ ẢNH---------------
@app.route('/process', methods=['POST'])
def process_image():

    file = request.files['image']
    img_bytes = np.frombuffer(file.read(), np.uint8)
    img = cv2.imdecode(img_bytes,cv2.IMREAD_GRAYSCALE)

    spatial = high_pass_spatial(img)
    frequency = high_pass_frequency(img)

    def encode_image(image):
        _, buffer = cv2.imencode('.png', image)
        return base64.b64encode(buffer).decode('utf-8')

    return jsonify({
        'spatial': encode_image(spatial),
        'frequency': encode_image(frequency)
    })

if __name__ == '__main__':
    app.run(debug=True)