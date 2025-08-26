from flask import Blueprint, jsonify
from app.utils.decorators import api_key_required
from app.models.follow import Follow
from app.models.user import User
from app.extensions import db

follows_bp = Blueprint('follows', __name__)


@follows_bp.route('/users/<int:user_id>/follow', methods=['POST'])
@api_key_required
def follow_user(current_user, user_id):
    # Нельзя подписаться на себя
    if current_user.id == user_id:
        return jsonify({
            'result': False,
            'error_type': 'Bad Request',
            'error_message': 'Cannot follow yourself'
        }), 400

    target_user = User.query.get_or_404(user_id)

    # Проверяем, не подписан ли уже
    existing_follow = Follow.query.filter_by(
        follower_id=current_user.id,
        followed_id=user_id
    ).first()

    if existing_follow:
        return jsonify({
            'result': False,
            'error_type': 'Conflict',
            'error_message': 'Already following this user'
        }), 409

    # Создаем подписку
    new_follow = Follow(
        follower_id=current_user.id,
        followed_id=user_id
    )

    db.session.add(new_follow)
    db.session.commit()

    return jsonify({'result': True})


@follows_bp.route('/users/<int:user_id>/follow', methods=['DELETE'])
@api_key_required
def unfollow_user(current_user, user_id):
    follow = Follow.query.filter_by(
        follower_id=current_user.id,
        followed_id=user_id
    ).first_or_404()

    db.session.delete(follow)
    db.session.commit()

    return jsonify({'result': True})