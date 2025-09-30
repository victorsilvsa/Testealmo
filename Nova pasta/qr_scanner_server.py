# qr_scanner_server.py
from flask import Flask, request, jsonify
from flask_cors import CORS
import cv2
import threading
import time
from pyzbar import pyzbar

app = Flask(__name__)
CORS(app)

# Global variables
camera = None
scanning = False
scanned_code = None
scanner_thread = None

def scanner_worker():
    global camera, scanning, scanned_code
    
    camera = cv2.VideoCapture(0)
    
    while scanning:
        ret, frame = camera.read()
        if not ret:
            continue
            
        # Decode QR codes
        barcodes = pyzbar.decode(frame)
        
        for barcode in barcodes:
            # Extract the QR code data
            barcode_data = barcode.data.decode('utf-8')
            scanned_code = barcode_data
            print(f"QR Code detectado: {barcode_data}")
            
        time.sleep(0.1)
    
    if camera:
        camera.release()

@app.route('/start_scanner', methods=['POST'])
def start_scanner():
    global scanning, scanner_thread
    
    if not scanning:
        scanning = True
        scanner_thread = threading.Thread(target=scanner_worker)
        scanner_thread.start()
        return jsonify({"status": "started"})
    
    return jsonify({"status": "already_running"})

@app.route('/stop_scanner', methods=['POST'])
def stop_scanner():
    global scanning, camera
    
    scanning = False
    if camera:
        camera.release()
    
    return jsonify({"status": "stopped"})

@app.route('/get_scanned_code', methods=['GET'])
def get_scanned_code():
    global scanned_code
    
    if scanned_code:
        return jsonify({"code": scanned_code})
    
    return jsonify({"code": None})

@app.route('/clear_scanned_code', methods=['POST'])
def clear_scanned_code():
    global scanned_code
    scanned_code = None
    return jsonify({"status": "cleared"})

if __name__ == '__main__':
    print("Iniciando servidor QR Scanner...")
    print("Instale as dependências: pip install flask flask-cors opencv-python pyzbar")
    app.run(host='localhost', port=8080, debug=True)

