from flask import Flask, request, jsonify
import threading
import logging
import json
import os
import time

app = Flask(__name__)

store = {}
lock = threading.RLock()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    handlers=[
        logging.FileHandler('kv.log'),
        logging.StreamHandler()
    ]
)

def save():
    with lock:
        data = dict(store)
    with open('data.json', 'w') as f:
        json.dump(data, f)

def load():
    if os.path.exists('data.json'):
        with open('data.json', 'r') as f:
            return json.load(f)
    return {}

def save_loop():
    while True:
        time.sleep(10)
        save()

@app.route('/<key>', methods=['GET'])
def get(key):
    with lock:
        if key not in store:
            logging.info(f"GET {key} -> NOT FOUND")
            return jsonify({'error': 'key not found'}), 404
        val = store[key]
    logging.info(f"GET {key} -> {val}")
    return jsonify({'key': key, 'value': val}), 200

@app.route('/<key>', methods=['POST'])
def put(key):
    body = request.get_json()
    if not body or 'value' not in body:
        return jsonify({'error': 'missing value'}), 400
    val = body['value']
    with lock:
        store[key] = val
    logging.info(f"PUT {key} = {val}")
    return jsonify({'key': key, 'value': val}), 200

@app.route('/<key>', methods=['DELETE'])
def delete(key):
    with lock:
        if key not in store:
            logging.info(f"DEL {key} -> NOT FOUND")
            return jsonify({'error': 'key not found'}), 404
        del store[key]
    logging.info(f"DEL {key}")
    return jsonify({'message': 'deleted'}), 200

if __name__ == '__main__':
    store.update(load())
    t = threading.Thread(target=save_loop, daemon=True)
    t.start()
    app.run(host='0.0.0.0', port=8080, threaded=True)