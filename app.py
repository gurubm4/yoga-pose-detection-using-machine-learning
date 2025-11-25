from flask import Flask, request, jsonify
from flask_cors import CORS
from yoga_pose_detection import start_pose_detection  # ✅ Import your detection logic

app = Flask(__name__)
CORS(app)  # Allow frontend access

@app.route('/')
def home():
    return jsonify({"message": "YogaAlign backend running"})

@app.route('/StartDetection', methods=['POST'])
def start_detection():
    data = request.get_json()
    pose = data.get('pose')

    if not pose:
        return jsonify({'message': 'No pose selected'}), 400

    # ✅ Run the detection (this opens webcam and compares angles)
    start_pose_detection(pose)
    return jsonify({'message': f'Detection complete for pose: {pose}'})

if __name__ == '__main__':
    # ✅ Run only the server here
    app.run(debug=True)
