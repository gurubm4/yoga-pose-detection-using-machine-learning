# backend/app.py
from flask import Flask, request, jsonify
from flask_cors import CORS
import threading
import time
from yoga_pose_detector_with_selection.py import start_pose_detection  # Your detection function

app = Flask(__name__)
CORS(app)  # Allows frontend to connect

@app.route('/start-detection', methods=['POST'])
def start_detection():
    data = request.get_json()
    pose_name = data.get('pose')
    
    if not pose_name:
        return jsonify({"error": "No pose selected"}), 400
    
    # Run detection in a separate thread so the response can return
    thread = threading.Thread(target=start_pose_detection, args=(pose_name,))
    thread.start()
    
    return jsonify({"message": f"Started detection for {pose_name}"}), 200

if __name__ == '__main__':
    app.run(debug=True)
