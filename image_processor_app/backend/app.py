import os
from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR)
TEMPLATE_DIR = os.path.join(ROOT_DIR, 'templates')
STATIC_DIR = os.path.join(ROOT_DIR, 'static')
UPLOAD_DIR = os.path.join(ROOT_DIR, 'uploads')
sys.path.append(BASE_DIR)
from processor import ImageProcessor

app = Flask(__name__, 
            template_folder=TEMPLATE_DIR, 
            static_folder=STATIC_DIR,
            static_url_path='/static')
CORS(app)

os.makedirs(UPLOAD_DIR, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_DIR

processor = ImageProcessor()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/process', methods=['POST'])
def process_image():
    if 'image' not in request.files:
        return jsonify({'error': 'No image uploaded'}), 400
    
    operation = request.form.get('operation')
    image_file = request.files['image']
    
    if not operation:
        return jsonify({'error': 'No operation selected'}), 400

    try:
        img_bytes = image_file.read()
        img = processor.to_opencv(img_bytes)

        if img is None:
            return jsonify({'error': 'Invalid image format'}), 400

        methods = {
            'addition': processor.addition,
            'subtraction': processor.subtraction,
            'division': processor.division,
            'complement': processor.complement,
            'lighting': processor.change_lighting,
            'swap_channels': processor.swap_channels,
            'remove_red': processor.remove_red,
            'stretching': processor.histogram_stretching,
            'equalization': processor.histogram_equalization,
            'average': processor.average_filter,
            'laplacian': processor.laplacian_filter,
            'max': processor.max_filter,
            'min': processor.min_filter,
            'median': processor.median_filter,
            'mode': processor.mode_filter,
            'salt_pepper': processor.salt_pepper_removal,
            'gaussian': processor.gaussian_noise_removal,
            'salt_pepper_noise': processor.add_salt_pepper_noise,
            'gaussian_noise': processor.add_gaussian_noise,
            'restore_sp_average': lambda img: processor.salt_pepper_removal(img, 'average'),
            'restore_sp_median': lambda img: processor.salt_pepper_removal(img, 'median'),
            'restore_sp_outlier': lambda img: processor.salt_pepper_removal(img, 'outlier'),
            'restore_g_average_filter': lambda img: processor.gaussian_noise_removal(img, 'average_filter'),
            'restore_g_image_averaging': lambda img: processor.gaussian_noise_removal(img, 'image_averaging'),
            'threshold_basic': processor.basic_global_threshold,
            'threshold_auto': processor.automatic_threshold,
            'threshold_adaptive': processor.adaptive_threshold,
            'sobel': processor.sobel_operator,
            'dilation': processor.dilation,
            'erosion': processor.erosion,
            'opening': processor.opening,
            'internal_boundary': processor.internal_boundary,
            'external_boundary': processor.external_boundary,
            'morph_gradient': processor.morphological_gradient,
            'bee_vision': processor.bee_vision,
            'cat_vision': processor.cat_vision,
            'color_blindness': processor.color_blindness
        }

        if operation in methods:
            processed = methods[operation](img)
        else:
            return jsonify({'error': f'Operation {operation} not found'}), 400

        result_base64 = processor.to_base64(processed)
        return jsonify({'processed_image': result_base64})

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
