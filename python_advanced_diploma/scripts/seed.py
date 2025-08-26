#!/usr/bin/env python3
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.tweet import Tweet
from app.models.like import Like
from app.models.follow import Follow
from app.models.media import Media
from datetime import datetime, timezone


def seed_database():
    app = create_app()

    with app.app_context():
        # Очищаем базу данных
        db.drop_all()
        db.create_all()

        # Создаем тестовых пользователей
        users = [
            User(username='user1', api_key='key1'),
            User(username='user2', api_key='key2'),
            User(username='user3', api_key='key3')
        ]

        for user in users:
            db.session.add(user)

        db.session.commit()

        # Создаем тестовые твиты
        tweets = [
            Tweet(content='Первый твит от user1', user_id=1),
            Tweet(content='Второй твит от user1', user_id=1),
            Tweet(content='Первый твит от user2', user_id=2),
            Tweet(content='Интересный твит от user3', user_id=3)
        ]

        for tweet in tweets:
            db.session.add(tweet)

        db.session.commit()

        # Создаем лайки
        likes = [
            Like(user_id=2, tweet_id=1),  # user2 лайкает твит user1
            Like(user_id=3, tweet_id=1),  # user3 лайкает твит user1
            Like(user_id=1, tweet_id=3),  # user1 лайкает твит user2
        ]

        for like in likes:
            db.session.add(like)

        # Создаем подписки
        follows = [
            Follow(follower_id=2, followed_id=1),  # user2 подписан на user1
            Follow(follower_id=3, followed_id=1),  # user3 подписан на user1
            Follow(follower_id=1, followed_id=2),  # user1 подписан на user2
        ]

        for follow in follows:
            db.session.add(follow)

        db.session.commit()

        print("✅ Тестовые данные успешно созданы!")
        print("API keys для тестирования:")
        for user in users:
            print(f"  {user.username}: {user.api_key}")


if __name__ == '__main__':
    seed_database()