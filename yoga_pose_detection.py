import cv2
import mediapipe as mp
import numpy as np
import tkinter as tk
from tkinter import messagebox
import os

# Pose dictionary
pose_dict = {
    "T-Pose": 1,
    "Tree Pose": 2,
    "Warrior II": 3,
    "Cobra Pose": 4,
    "Downward Dog": 5,
    "Tadasana Samasthiti": 6,
    "Tadasana Urdhva Hastasana": 7,
    "Tadasana Urdhva Baddha Hastasana": 8,
    "Tadasana Paschima Baddha Namaskar": 9,
    "Tadasana Paschima Namaskar": 10,
    "Tadasana Gomukhasana": 11
}

# Angle calculation
def calculate_angle(a, b, c):
    a, b, c = np.array(a), np.array(b), np.array(c)
    radians = np.arctan2(c[1]-b[1], c[0]-b[0]) - np.arctan2(a[1]-b[1], a[0]-b[0])
    angle = np.abs(radians * 180.0 / np.pi)
    return 360 - angle if angle > 180.0 else angle

# Main detection function
def start_pose_detection(pose_selected):
    mp_drawing = mp.solutions.drawing_utils
    mp_pose = mp.solutions.pose

    cap = cv2.VideoCapture(0)
    cap.set(3, 1280)
    cap.set(4, 720)

    ref_image_path = f"pose_images/{pose_selected.lower().replace(' ', '_')}.jpg"
    ref_img = cv2.imread(ref_image_path)
    if ref_img is not None:
        ref_img = cv2.resize(ref_img, (320, 480))
    else:
        print(f"Warning: Reference image not found at {ref_image_path}")
        ref_img = None

    with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = pose.process(image)
            image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

            try:
                landmarks = results.pose_landmarks.landmark

                def get_point(part):
                    return [landmarks[mp_pose.PoseLandmark[part].value].x,
                            landmarks[mp_pose.PoseLandmark[part].value].y]

                ls, le, lw = get_point("LEFT_SHOULDER"), get_point("LEFT_ELBOW"), get_point("LEFT_WRIST")
                rs, re, rw = get_point("RIGHT_SHOULDER"), get_point("RIGHT_ELBOW"), get_point("RIGHT_WRIST")
                lh, lk, la = get_point("LEFT_HIP"), get_point("LEFT_KNEE"), get_point("LEFT_ANKLE")
                rh, rk, ra = get_point("RIGHT_HIP"), get_point("RIGHT_KNEE"), get_point("RIGHT_ANKLE")

                mp_drawing.draw_landmarks(image, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)
                feedback, color = "", (0, 0, 255)

                # Pose detection logic
                if pose_selected == "T-Pose":
                    if 160 < calculate_angle(ls, le, lw) < 180 and 160 < calculate_angle(rs, re, rw) < 180:
                        feedback, color = "✅ T-Pose Correct", (0, 255, 0)
                    else:
                        feedback = "❌ Stretch arms straight"

                elif pose_selected == "Tree Pose":
                    if 160 < calculate_angle(lh, lk, la) < 180 and ra[1] < rk[1] - 0.05:
                        feedback, color = "✅ Tree Pose Correct", (0, 255, 0)
                    else:
                        feedback = "❌ Balance on one leg, lift the other"

                elif pose_selected == "Warrior II":
                    if 80 < calculate_angle(lh, lk, la) < 100 and 160 < calculate_angle(rh, rk, ra) < 180:
                        feedback, color = "✅ Warrior II Correct", (0, 255, 0)
                    else:
                        feedback = "❌ Bend front leg, stretch arms"

                elif pose_selected == "Cobra Pose":
                    shoulder_angle = calculate_angle(le, ls, lh)
                    if 40 < shoulder_angle < 70:
                        feedback, color = "✅ Cobra Pose Correct", (0, 255, 0)
                    else:
                        feedback = "❌ Arch back and lift chest"

                elif pose_selected == "Downward Dog":
                    hip_angle = calculate_angle(ls, lh, la)
                    if 40 < hip_angle < 90:
                        feedback, color = "✅ Downward Dog Correct", (0, 255, 0)
                    else:
                        feedback = "❌ Form V shape with your body"

                elif pose_selected == "Tadasana Samasthiti":
                    if 160 < calculate_angle(ls, le, lw) < 200 and 160 < calculate_angle(rs, re, rw) < 200:
                        feedback, color = "✅ Tadasana Samasthiti Correct", (0, 255, 0)
                    else:
                        feedback = "❌ Stand tall with arms by sides"

                elif pose_selected == "Tadasana Urdhva Hastasana":
                    if 310 < calculate_angle(ls, le, lw) < 350 and 310 < calculate_angle(rs, re, rw) < 350:
                        feedback, color = "✅ Tadasana Urdhva Hastasana Correct", (0, 255, 0)
                    else:
                        feedback = "❌ Stretch arms upward"

                elif pose_selected == "Tadasana Urdhva Baddha Hastasana":
                    if 70 < calculate_angle(ls, le, lw) < 110:
                        feedback, color = "✅ Urdhva Baddha Hastasana Correct", (0, 255, 0)
                    else:
                        feedback = "❌ Clasp hands behind head"

                elif pose_selected == "Tadasana Paschima Baddha Namaskar":
                    if abs(lw[0] - rw[0]) < 0.1:
                        feedback, color = "✅ Paschima Baddha Namaskar Correct", (0, 255, 0)
                    else:
                        feedback = "❌ Join hands behind back"

                elif pose_selected == "Tadasana Paschima Namaskar":
                    if abs(lw[0] - rw[0]) < 0.1 and abs(lw[1] - rw[1]) < 0.1:
                        feedback, color = "✅ Paschima Namaskar Correct", (0, 255, 0)
                    else:
                        feedback = "❌ Fold palms behind back"

                elif pose_selected == "Tadasana Gomukhasana":
                    if abs(le[1] - re[1]) > 0.15:
                        feedback, color = "✅ Gomukhasana Correct", (0, 255, 0)
                    else:
                        feedback = "❌ Cross arms behind back"

                cv2.putText(image, feedback, (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, color, 3)

            except Exception as e:
                cv2.putText(image, "Pose not detected", (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 255), 2)

            image = cv2.resize(image, (960, 480))
            if ref_img is not None:
                combined = cv2.hconcat([image, ref_img])
                cv2.imshow(f"Yoga Pose: {pose_selected}", combined)
            else:
                cv2.imshow(f"Yoga Pose: {pose_selected}", image)

            if cv2.waitKey(10) & 0xFF == ord('q'):
                break

    cap.release()
    cv2.destroyAllWindows()

# GUI using tkinter
def launch_gui():
    window = tk.Tk()
    window.title("Yoga Pose Detector")
    window.geometry("400x400")

    label = tk.Label(window, text="Select a Yoga Pose", font=("Arial", 16))
    label.pack(pady=10)

    selected_pose = tk.StringVar()
    listbox = tk.Listbox(window, listvariable=tk.StringVar(value=list(pose_dict.keys())), height=15)
    listbox.pack()

    def detect():
        try:
            selected = listbox.get(listbox.curselection())
            window.destroy()
            start_pose_detection(selected)
        except:
            messagebox.showerror("Error", "Please select a pose")

    tk.Button(window, text="Start Detection", command=detect, font=("Arial", 14), bg="green", fg="white").pack(pady=10)
    window.mainloop()

# Launch GUI
#launch_gui()
