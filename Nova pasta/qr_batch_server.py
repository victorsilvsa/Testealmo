
from flask import Flask, request, jsonify
from flask_cors import CORS
import qrcode
import io
import base64
import threading
import time
from PIL import Image
import json

app = Flask(__name__)
CORS(app)

# Global variables for batch processing
batch_progress = {'completed': 0, 'total': 0, 'qr_codes': []}
is_processing = False

def generate_qr_batch_worker(products):
    global batch_progress, is_processing
    
    is_processing = True
    batch_progress = {'completed': 0, 'total': len(products), 'qr_codes': []}
    
    try:
        for i, (code, product) in enumerate(products.items()):
            # Generate QR code
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(product.get('code', code))
            qr.make(fit=True)
            
            # Create image
            img = qr.make_image(fill_color="black", back_color="white")
            
            # Convert to base64
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            img_base64 = base64.b64encode(buffer.getvalue()).decode()
            
            # Store result
            batch_progress['qr_codes'].append({
                'code': product.get('code', code),
                'name': product.get('name', f'Produto {code}'),
                'image_base64': img_base64
            })
            
            batch_progress['completed'] = i + 1
            
            # Small delay to prevent overwhelming
            if i % 50 == 0:
                time.sleep(0.1)
                
    except Exception as e:
        print(f"Error generating QR codes: {e}")
    finally:
        is_processing = False

@app.route('/generate_qr_batch', methods=['POST'])
def generate_qr_batch():
    global is_processing
    
    if is_processing:
        return jsonify({'error': 'Batch generation already in progress'}), 400
    
    data = request.json
    products = data.get('products', {})
    
    if not products:
        return jsonify({'error': 'No products provided'}), 400
    
    # Start batch processing in background thread
    thread = threading.Thread(target=generate_qr_batch_worker, args=(products,))
    thread.daemon = True
    thread.start()
    
    return jsonify({'message': 'Batch generation started', 'total': len(products)})

@app.route('/qr_progress', methods=['GET'])
def get_progress():
    return jsonify(batch_progress)

@app.route('/get_qr_batch', methods=['GET'])
def get_qr_batch():
    if is_processing:
        return jsonify({'error': 'Generation still in progress'}), 400
    
    return jsonify({
        'qr_codes': batch_progress['qr_codes'],
        'total': batch_progress['total']
    })

@app.route('/clear_batch', methods=['POST'])
def clear_batch():
    global batch_progress, is_processing
    batch_progress = {'completed': 0, 'total': 0, 'qr_codes': []}
    is_processing = False
    return jsonify({'message': 'Batch cleared'})

if __name__ == '__main__':
    print("🚀 Servidor QR Batch iniciado em http://localhost:8080")
    print("📦 Otimizado para processar milhares de produtos")
    app.run(host='0.0.0.0', port=8080, debug=True)

