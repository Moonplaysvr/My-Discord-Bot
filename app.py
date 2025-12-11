from flask import Flask, render_template, jsonify, request
import json
import os
import threading
from ai_engine import local_ai
from content_filter import content_filter

app = Flask(__name__)
app.config['SECRET_KEY'] = os.urandom(24)

bot_running = False

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/models', methods=['GET'])
def get_models():
    return jsonify({
        'models': local_ai.get_all_models(),
        'active_model': local_ai.active_model_id
    })

@app.route('/api/models', methods=['POST'])
def add_model():
    data = request.json
    
    required_fields = ['id', 'name', 'personality']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Missing required field: {field}'}), 400
    
    model_data = {
        'id': data['id'],
        'name': data['name'],
        'personality': data['personality'],
        'temperature': data.get('temperature', 0.7),
        'max_tokens': data.get('max_tokens', 150)
    }
    
    model_id = local_ai.add_model(model_data)
    return jsonify({
        'message': 'Model added successfully',
        'model': local_ai.models[model_id]
    })

@app.route('/api/models/<model_id>', methods=['GET'])
def get_model(model_id):
    if model_id in local_ai.models:
        return jsonify(local_ai.models[model_id])
    return jsonify({'error': 'Model not found'}), 404

@app.route('/api/models/<model_id>', methods=['PUT'])
def update_model(model_id):
    if model_id not in local_ai.models:
        return jsonify({'error': 'Model not found'}), 404
    
    data = request.json
    model = local_ai.models[model_id]
    
    if 'name' in data:
        model['name'] = data['name']
    if 'personality' in data:
        model['personality'] = data['personality']
    if 'temperature' in data:
        model['temperature'] = data['temperature']
    if 'max_tokens' in data:
        model['max_tokens'] = data['max_tokens']
    
    local_ai.save_models()
    
    return jsonify({
        'message': 'Model updated successfully',
        'model': model
    })

@app.route('/api/models/<model_id>', methods=['DELETE'])
def delete_model(model_id):
    if local_ai.delete_model(model_id):
        return jsonify({'message': 'Model deleted successfully'})
    return jsonify({'error': 'Cannot delete model (may be default or not found)'}), 400

@app.route('/api/models/<model_id>/select', methods=['POST'])
def select_model(model_id):
    if local_ai.set_active_model(model_id):
        return jsonify({
            'message': 'Model selected successfully',
            'active_model': model_id
        })
    return jsonify({'error': 'Model not found'}), 404

@app.route('/api/filter', methods=['GET'])
def get_filter():
    return jsonify(content_filter.get_status())

@app.route('/api/filter', methods=['PUT'])
def update_filter():
    data = request.json
    
    if 'enabled' in data:
        content_filter.set_enabled(data['enabled'])
    if 'strictness' in data:
        content_filter.set_strictness(data['strictness'])
    
    local_ai.save_models()
    
    return jsonify(content_filter.get_status())

@app.route('/api/status', methods=['GET'])
def get_status():
    return jsonify({
        'bot_running': bot_running,
        'models_count': len(local_ai.models),
        'active_model': local_ai.active_model_id,
        'filter_enabled': content_filter.enabled
    })

@app.route('/api/chat', methods=['POST'])
def api_chat():
    data = request.json
    message = data.get('message', '')
    user_id = data.get('user_id', 'web_user')
    
    if not message:
        return jsonify({'error': 'Message is required'}), 400
    
    response = local_ai.generate_response(user_id, message)
    return jsonify({
        'response': response,
        'model': local_ai.get_active_model()['name']
    })

@app.after_request
def add_header(response):
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

def set_bot_status(status):
    global bot_running
    bot_running = status

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
