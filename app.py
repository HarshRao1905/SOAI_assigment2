from flask import Flask, render_template, request, jsonify
import os

app = Flask(__name__)

# Route to serve the page
@app.route('/')
def index():
    return render_template('index.html')

# Route to handle file upload
@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    file_info = {
        'filename': file.filename,
        'size': len(file.read()),  # size in bytes
        'type': file.content_type
    }
    file.seek(0)  # Reset file pointer if needed
    return jsonify(file_info)

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, debug=True)
