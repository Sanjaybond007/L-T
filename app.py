from flask import Flask, render_template, request, jsonify, send_file
import cv2
import numpy as np
import tempfile
import pandas as pd
import matplotlib.pyplot as plt
import os
import base64
from io import BytesIO
from werkzeug.utils import secure_filename
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 64 * 1024 * 1024  # increased to 64MB for safety

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# ---------- JSON SAFE CONVERTER ----------
def make_json_safe(obj):
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.floating):
        return float(obj)
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, list):
        return [make_json_safe(i) for i in obj]
    if isinstance(obj, dict):
        return {k: make_json_safe(v) for k, v in obj.items()}
    return obj


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/test')
def test():
    return jsonify({
        'status': 'success',
        'message': 'Road Completion Dashboard is running!',
        'version': '1.1.0'
    })


@app.route('/upload', methods=['POST'])
def upload_video():
    try:
        if 'video' not in request.files:
            return jsonify({'error': 'No video file provided'}), 400

        file = request.files['video']

        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type'}), 400

        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        print(f"Processing video: {filename}")

        results = process_video(filepath)

        # remove file after processing to save disk space
        if os.path.exists(filepath):
            os.remove(filepath)

        safe_results = make_json_safe(results)
        return jsonify(safe_results)

    except Exception as e:
        import traceback
        print(traceback.format_exc())
        return jsonify({'error': f'Error processing video: {str(e)}'}), 500


def process_video(video_path):
    print(f"Starting video processing for: {video_path}")

    tolerance = 20
    immediate_fraction = 0.05
    frame_resize = 240  # larger so annotation thumbnails are clearer

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise Exception("Could not open video")

    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)

    target_high = np.array([141, 169, 205])
    target_low = np.array([128, 156, 196])

    frame_idx = []
    fraction_plain = []
    first_incomplete_frame = None
    frame_count = 0

    # We'll generate annotations every `step` frames (e.g., roughly 4-8 per second)
    step = max(1, int(round(fps / 4)))  # target ~4 annotations per second
    annotations = []  # each: {'frame': idx, 'image': base64, 'fraction': f}

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1

        # Resize preserving aspect ratio
        h, w = frame.shape[:2]
        new_h = int(h * (frame_resize / w))
        small = cv2.resize(frame, (frame_resize, new_h))
        rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
        pixels = rgb.reshape(-1, 3)

        dist_high = np.linalg.norm(pixels - target_high, axis=1)
        dist_low = np.linalg.norm(pixels - target_low, axis=1)
        plain_mask = (dist_high < tolerance) | (dist_low < tolerance)
        fraction = float(np.sum(plain_mask) / pixels.shape[0])

        frame_idx.append(int(frame_count))
        fraction_plain.append(float(fraction))

        if fraction >= 0.15 and first_incomplete_frame is None:
            first_incomplete_frame = int(frame_count)

        # Create annotation thumbnail every `step` frames
        if frame_count % step == 0:
            try:
                # create overlay mask (same size as small)
                mask = plain_mask.reshape(small.shape[0], small.shape[1]).astype(np.uint8) * 255
                mask_colored = cv2.merge([np.zeros_like(mask), np.zeros_like(mask), mask])  # blue-ish channel in BGR
                overlay = small.copy()

                # color the mask area with semi-transparent blue overlay
                alpha = 0.45
                colored_mask_bgr = np.zeros_like(small)
                colored_mask_bgr[:, :, 0] = mask  # blue channel
                cv2.addWeighted(colored_mask_bgr, alpha, overlay, 1 - alpha, 0, overlay)

                # annotate fraction text
                txt = f"f={fraction:.3f} (frame {frame_count})"
                cv2.putText(overlay, txt, (8, overlay.shape[0] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)

                # encode overlay to base64 png
                _, buf = cv2.imencode('.png', overlay)
                img_b64 = base64.b64encode(buf.tobytes()).decode('utf-8')

                annotations.append({
                    'frame': int(frame_count),
                    'image': img_b64,
                    'fraction': float(fraction)
                })
            except Exception as e:
                print("Annotation creation failed for frame", frame_count, e)

    cap.release()

    completed = sum(f < immediate_fraction for f in fraction_plain)
    incomplete = frame_count - completed

    plot1_data = generate_fraction_plot(frame_idx, fraction_plain, immediate_fraction)
    plot2_data = generate_completion_plot(completed, incomplete)

    df = pd.DataFrame({
        "Frame": frame_idx,
        "Fraction_Plain_Incomplete": fraction_plain
    })
    csv_data = df.to_csv(index=False)

    return {
        'frame_count': int(frame_count),
        'fps': float(fps),
        'completed_frames': int(completed),
        'incomplete_frames': int(incomplete),
        'first_incomplete_frame': first_incomplete_frame,
        'incomplete_percentage': float(round((incomplete / frame_count) * 100, 2)) if frame_count else 0.0,
        'fraction_data': {
            'frames': frame_idx,
            'fractions': fraction_plain
        },
        'plot1': plot1_data,
        'plot2': plot2_data,
        'csv_data': csv_data,
        'annotations': annotations,  # list of base64 images and frame indices
        'annotation_step': step
    }


def generate_fraction_plot(frame_idx, fraction_plain, immediate_fraction):
    plt.figure(figsize=(12, 3))
    plt.plot(frame_idx, fraction_plain, linewidth=2)
    plt.axhline(immediate_fraction, linestyle='--', linewidth=2)
    plt.xlabel("Frame")
    plt.ylabel("Fraction Incomplete")
    plt.ylim(0, 1)
    plt.grid(True)
    plt.tight_layout()

    img_buffer = BytesIO()
    plt.savefig(img_buffer, format='png', dpi=300)
    img_buffer.seek(0)
    img_str = base64.b64encode(img_buffer.read()).decode()
    plt.close()

    return img_str


def generate_completion_plot(completed, incomplete):
    plt.figure(figsize=(8, 4))
    bars = plt.bar(["Completed", "Incomplete"], [completed, incomplete])

    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width() / 2, height, str(int(height)),
                 ha='center', va='bottom')

    plt.ylabel("Frames")
    plt.title("Road Completion Analysis")
    plt.tight_layout()

    img_buffer = BytesIO()
    plt.savefig(img_buffer, format='png', dpi=300)
    img_buffer.seek(0)
    img_str = base64.b64encode(img_buffer.read()).decode()
    plt.close()

    return img_str


@app.route('/download_csv', methods=['POST'])
def download_csv():
    try:
        data = request.get_json()
        csv_data = data.get('csv_data', '')

        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.csv')
        temp_file.write(csv_data.encode('utf-8'))
        temp_file.close()

        return send_file(
            temp_file.name,
            as_attachment=True,
            download_name='road_completion_analysis.csv',
            mimetype='text/csv'
        )

    except Exception as e:
        return jsonify({'error': f'CSV generation failed: {str(e)}'}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=3000)
