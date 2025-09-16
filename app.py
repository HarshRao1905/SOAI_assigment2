from flask import Flask, render_template, request, jsonify
import os
import google.generativeai as genai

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

# Route to handle Gemini prompt
@app.route('/gemini', methods=['POST'])
def gemini_endpoint():
    data = request.get_json(silent=True) or {}
    prompt = (data.get('prompt') or '').strip()
    model_name = (data.get('model') or 'gemini-1.5-flash')

    if not prompt:
        return jsonify({'error': 'Prompt is required'}), 400

    api_key = os.environ.get('GOOGLE_API_KEY')
    if not api_key:
        return jsonify({'error': 'Server missing GOOGLE_API_KEY'}), 500

    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(prompt)
        text = getattr(response, 'text', None)
        if not text and hasattr(response, 'candidates'):
            # Fallback to concatenating parts if .text is not populated
            texts = []
            for cand in response.candidates or []:
                for part in getattr(cand, 'content', {}).get('parts', []):
                    if hasattr(part, 'text'):
                        texts.append(part.text)
            text = "\n".join(texts) if texts else ''

        return jsonify({'text': text or ''})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000, debug=True)
