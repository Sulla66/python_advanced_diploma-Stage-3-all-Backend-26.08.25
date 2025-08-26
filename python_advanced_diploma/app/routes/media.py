from flask import Blueprint, request, jsonify, current_app, send_file
from werkzeug.utils import secure_filename
from app.utils.decorators import api_key_required
from app.models.media import Media
from app.models.user import User
from app.extensions import db
import os
from datetime import datetime

media_bp = Blueprint('media', __name__)


def allowed_file(filename):
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in current_app.config[
            'ALLOWED_EXTENSIONS']


@media_bp.route('/media', methods=['POST'])
@api_key_required
def upload_media(current_user):
    if 'file' not in request.files:
        return jsonify({
            'result': False,
            'error_type': 'Bad Request',
            'error_message': 'No file provided'
        }), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({
            'result': False,
            'error_type': 'Bad Request',
            'error_message': 'No file selected'
        }), 400

    if not allowed_file(file.filename):
        return jsonify({
            'result': False,
            'error_type': 'Bad Request',
            'error_message': 'File type not allowed'
        }), 400

    # Проверка размера файла
    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)

    if file_size > current_app.config['MAX_FILE_SIZE']:
        return jsonify({
            'result': False,
            'error_type': 'Bad Request',
            'error_message': 'File too large'
        }), 400

    # Сохранение файла
    original_filename = secure_filename(file.filename)
    timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S_%f')
    filename = f"{current_user.id}_{timestamp}_{original_filename}"

    upload_folder = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_folder, exist_ok=True)
    file_path = os.path.join(upload_folder, filename)

    file.save(file_path)

    # Сохранение в БД
    media = Media(
        filename=filename,
        original_filename=original_filename,
        mime_type=file.mimetype,
        file_size=file_size,
        user_id=current_user.id
    )

    db.session.add(media)
    db.session.commit()

    return jsonify({
        'result': True,
        'media': media.to_dict()
    }), 201


@media_bp.route('/media/<int:media_id>', methods=['GET'])
@api_key_required
def get_media(current_user, media_id):
    media = Media.query.get_or_404(media_id)

    # Проверяем что пользователь имеет доступ к файлу
    if media.user_id != current_user.id:
        return jsonify({
            'result': False,
            'error_type': 'Forbidden',
            'error_message': 'Access denied'
        }), 403

    file_path = os.path.join(current_app.config['UPLOAD_FOLDER'],
                             media.filename)

    if not os.path.exists(file_path):
        return jsonify({
            'result': False,
            'error_type': 'Not Found',
            'error_message': 'File not found'
        }), 404

    return send_file(file_path, as_attachment=False)


@media_bp.route('/media/<int:media_id>/info', methods=['GET'])
@api_key_required
def get_media_info(current_user, media_id):
    media = Media.query.get_or_404(media_id)

    if media.user_id != current_user.id:
        return jsonify({
            'result': False,
            'error_type': 'Forbidden',
            'error_message': 'Access denied'
        }), 403

    return jsonify({
        'result': True,
        'media': media.to_dict()
    })