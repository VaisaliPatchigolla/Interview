from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
import os
import datetime
import subprocess

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/interview')
def interview():
    return render_template('interview.html')

@app.route('/upload', methods=['POST'])
def upload():
    if 'video' not in request.files:
        return 'No video file in request', 400

    file = request.files['video']
    if file.filename == '':
        return 'No selected file', 400

    if file:
        # Generate base filename
        timestamp = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
        base_name = f"recording_{timestamp}"
        webm_filename = secure_filename(f"{base_name}.webm")
        webm_path = os.path.join(app.config['UPLOAD_FOLDER'], webm_filename)

        # Save temporarily as .webm
        file.save(webm_path)

        # Convert to .mp4
        mp4_filename = f"{base_name}.mp4"
        mp4_path = os.path.join(app.config['UPLOAD_FOLDER'], mp4_filename)

        try:
            subprocess.run(['ffmpeg', '-y', '-i', webm_path, mp4_path], check=True)
            os.remove(webm_path)  # Delete .webm after conversion
            print(f"Saved {mp4_filename}")
        except subprocess.CalledProcessError as e:
            print(f"Error: {e}")
            return 'Conversion failed', 500

        return f'MP4 file saved: {mp4_filename}', 200

    return 'Something went wrong', 500

if __name__ == '__main__':
    app.run(debug=True)
