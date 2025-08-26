from flask import Blueprint, request, jsonify
from app.utils.decorators import api_key_required
from app.models.tweet import Tweet, tweet_media
from app.models.media import Media
from app.models.like import Like
from app.extensions import db

tweets_bp = Blueprint('tweets', __name__)


@tweets_bp.route('/tweets', methods=['POST'])
@api_key_required
def create_tweet(current_user):
    data = request.get_json()

    if not data or 'tweet_data' not in data:
        return jsonify({
            'result': False,
            'error_type': 'Bad Request',
            'error_message': 'Missing tweet_data'
        }), 400

    # Создаем твит
    new_tweet = Tweet(
        content=data['tweet_data'],
        user_id=current_user.id
    )

    # Привязываем медиа, если указаны
    media_ids = data.get('tweet_media_ids', [])
    if media_ids:
        # Проверяем, что медиа принадлежат пользователю
        media_list = Media.query.filter(
            Media.id.in_(media_ids),
            Media.user_id == current_user.id
        ).all()
        new_tweet.media.extend(media_list)

    db.session.add(new_tweet)
    db.session.commit()

    return jsonify({
        'result': True,
        'tweet_id': new_tweet.id
    }), 201


@tweets_bp.route('/tweets/<int:tweet_id>', methods=['DELETE'])
@api_key_required
def delete_tweet(current_user, tweet_id):
    tweet = Tweet.query.get_or_404(tweet_id)

    if tweet.user_id != current_user.id:
        return jsonify({
            'result': False,
            'error_type': 'Forbidden',
            'error_message': 'You can only delete your own tweets'
        }), 403

    db.session.delete(tweet)
    db.session.commit()

    return jsonify({'result': True})


@tweets_bp.route('/tweets/<int:tweet_id>/likes', methods=['POST'])
@api_key_required
def like_tweet(current_user, tweet_id):
    tweet = Tweet.query.get_or_404(tweet_id)

    # Проверяем, что пользователь имеет доступ к твиту
    from app.models.follow import Follow
    if tweet.user_id != current_user.id:
        is_following = Follow.query.filter_by(
            follower_id=current_user.id,
            followed_id=tweet.user_id
        ).first()
        if not is_following:
            return jsonify({
                'result': False,
                'error_type': 'Forbidden',
                'error_message': 'You can only like tweets from users you follow'
            }), 403

    # Проверяем, нет ли уже лайка
    existing_like = Like.query.filter_by(
        user_id=current_user.id,
        tweet_id=tweet_id
    ).first()

    if existing_like:
        return jsonify({
            'result': False,
            'error_type': 'Conflict',
            'error_message': 'You already liked this tweet'
        }), 409

    # Создаем лайк
    new_like = Like(
        user_id=current_user.id,
        tweet_id=tweet_id
    )

    db.session.add(new_like)
    db.session.commit()

    return jsonify({'result': True})


@tweets_bp.route('/tweets/<int:tweet_id>/likes', methods=['DELETE'])
@api_key_required
def unlike_tweet(current_user, tweet_id):
    tweet = Tweet.query.get_or_404(tweet_id)

    # Проверяем права доступа
    from app.models.follow import Follow
    if tweet.user_id != current_user.id:
        is_following = Follow.query.filter_by(
            follower_id=current_user.id,
            followed_id=tweet.user_id
        ).first()
        if not is_following:
            return jsonify({
                'result': False,
                'error_type': 'Forbidden',
                'error_message': 'You can only unlike tweets from users you follow'
            }), 403

    like = Like.query.filter_by(
        user_id=current_user.id,
        tweet_id=tweet_id
    ).first_or_404()

    db.session.delete(like)
    db.session.commit()

    return jsonify({'result': True})


@tweets_bp.route('/tweets', methods=['GET'])
@api_key_required
def get_tweets_feed(current_user):
    # Получаем ID пользователей, на которых подписан текущий пользователь
    from app.models.follow import Follow
    following_ids = [f.followed_id for f in current_user.following]
    following_ids.append(current_user.id)  # Добавляем свои твиты

    # Получаем твиты от этих пользователей
    tweets = Tweet.query.filter(Tweet.user_id.in_(following_ids)).all()

    # Сортируем по количеству лайков (популярности)
    tweets_sorted = sorted(tweets, key=lambda t: len(t.likes), reverse=True)

    return jsonify({
        'result': True,
        'tweets': [tweet.to_dict() for tweet in tweets_sorted]
    })