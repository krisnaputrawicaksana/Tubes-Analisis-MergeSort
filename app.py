from flask import Flask, render_template, request, jsonify
import time
import random
import sys
import matplotlib
import matplotlib.pyplot as plt
import os

# PENTING: Gunakan backend 'Agg' agar tidak error GUI di server Flask
matplotlib.use('Agg')

app = Flask(__name__)
sys.setrecursionlimit(200000)

# Pastikan folder static ada untuk menyimpan gambar
if not os.path.exists('static'):
    os.makedirs('static')

# Simpan riwayat eksekusi untuk grafik: [ (N, Waktu, Tipe) ]
HISTORY = {
    'recursive': {'x': [], 'y': []},
    'iterative': {'x': [], 'y': []}
}

# --- FUNGSI UPDATE GRAFIK ---
def update_graph_file():
    plt.figure(figsize=(10, 6))
    
    # Plot Data Rekursif (Garis Biru)
    if HISTORY['recursive']['x']:
        # Sort data agar garisnya nyambung urut
        combined = sorted(zip(HISTORY['recursive']['x'], HISTORY['recursive']['y']))
        x_rec = [c[0] for c in combined]
        y_rec = [c[1] for c in combined]
        plt.plot(x_rec, y_rec, label='Rekursif', marker='o', color='blue')

    # Plot Data Iteratif (Garis Merah Putus-putus)
    if HISTORY['iterative']['x']:
        combined = sorted(zip(HISTORY['iterative']['x'], HISTORY['iterative']['y']))
        x_iter = [c[0] for c in combined]
        y_iter = [c[1] for c in combined]
        plt.plot(x_iter, y_iter, label='Iteratif', marker='x', linestyle='--', color='red')

    plt.title('Real-time Performance Graph (Descending Sort)')
    plt.xlabel('Jumlah Data (N)')
    plt.ylabel('Waktu Eksekusi (Detik)')
    plt.legend()
    plt.grid(True)
    
    # Simpan ke folder static agar bisa diakses HTML
    path = os.path.join('static', 'grafik_live.png')
    # Hapus file lama jika ada agar tidak cache
    if os.path.exists(path):
        try:
            os.remove(path)
        except:
            pass
    plt.savefig(path)
    plt.close() # Tutup plot agar memori tidak bocor

# --- 1. MERGE SORT REKURSIF (DESCENDING) ---
def merge_sort_recursive(arr):
    if len(arr) > 1:
        mid = len(arr) // 2
        left_half = arr[:mid]
        right_half = arr[mid:]

        merge_sort_recursive(left_half)
        merge_sort_recursive(right_half)

        i = j = k = 0
        while i < len(left_half) and j < len(right_half):
            # LOGIKA DESCENDING: Gunakan tanda LEBIH BESAR (>)
            if left_half[i] > right_half[j]: 
                arr[k] = left_half[i]
                i += 1
            else:
                arr[k] = right_half[j]
                j += 1
            k += 1

        while i < len(left_half):
            arr[k] = left_half[i]; i += 1; k += 1
        while j < len(right_half):
            arr[k] = right_half[j]; j += 1; k += 1

# --- 2. MERGE SORT ITERATIF (DESCENDING) ---
def merge_sort_iterative(arr):
    width = 1
    n = len(arr)
    while width < n:
        l = 0
        while l < n:
            r = min(l + (width * 2) - 1, n - 1)
            m = min(l + width - 1, n - 1)
            if m < r:
                merge(arr, l, m, r)
            l += width * 2
        width *= 2

# Helper function untuk Iteratif
def merge(arr, l, m, r):
    n1 = m - l + 1
    n2 = r - m
    L = [0] * n1
    R = [0] * n2
    for i in range(n1): L[i] = arr[l + i]
    for j in range(n2): R[j] = arr[m + 1 + j]
    
    i = 0; j = 0; k = l
    while i < n1 and j < n2:
        # LOGIKA DESCENDING: Gunakan tanda LEBIH BESAR SAMA DENGAN (>=)
        if L[i] >= R[j]: 
            arr[k] = L[i]; i += 1
        else:
            arr[k] = R[j]; j += 1
        k += 1
    while i < n1: arr[k] = L[i]; i += 1; k += 1
    while j < n2: arr[k] = R[j]; j += 1; k += 1

# --- ROUTES ---
@app.route('/')
def index():
    # Reset grafik saat pertama buka (opsional)
    update_graph_file()
    return render_template('index.html')

@app.route('/process', methods=['POST'])
def process():
    data = request.json
    n_size = int(data.get('size'))
    algo_type = data.get('type') # 'recursive' atau 'iterative'

    arr_data = [random.randint(1, 100000) for _ in range(n_size)]
    
    start_time = time.perf_counter()
    if algo_type == 'recursive':
        merge_sort_recursive(arr_data)
    else:
        merge_sort_iterative(arr_data)
    duration = time.perf_counter() - start_time

    # Simpan ke History & Update Grafik
    HISTORY[algo_type]['x'].append(n_size)
    HISTORY[algo_type]['y'].append(duration)
    update_graph_file()

    return jsonify({
        'status': 'success',
        'time': f"{duration:.6f}",
        'algo': algo_type.capitalize(),
        'top_data': arr_data[:10], # Mengirim 10 data teratas (Ranking Tertinggi)
        'graph_url': '/static/grafik_live.png'
    })

if __name__ == '__main__':
    app.run(debug=True)