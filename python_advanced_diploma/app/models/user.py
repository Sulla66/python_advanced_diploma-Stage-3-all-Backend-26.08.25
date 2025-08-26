from app.extensions import db


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    api_key = db.Column(db.String(255), unique=True, nullable=True)

    tweets = db.relationship('Tweet', backref='author', lazy=True,
                             cascade='all, delete-orphan')
    likes = db.relationship('Like', backref='user', lazy=True,
                            cascade='all, delete-orphan')

    # Я подписан на этих пользователей
    following = db.relationship('Follow',
                                foreign_keys='Follow.follower_id',
                                backref='follower_user',
                                lazy=True)

    # Эти пользователи подписаны на меня
    followers = db.relationship('Follow',
                                foreign_keys='Follow.followed_id',
                                backref='followed_user',
                                lazy=True)

    def __repr__(self):
        return f'<User {self.username}>'

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.username,
            # Подписчики: кто подписан на меня
            'followers': [
                {'id': f.follower_user.id, 'name': f.follower_user.username}
                for f in self.followers],
            # Подписки: на кого подписан я
            'following': [
                {'id': f.followed_user.id, 'name': f.followed_user.username}
                for f in self.following]
        }
