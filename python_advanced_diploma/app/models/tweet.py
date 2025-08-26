from app.extensions import db
from datetime import datetime, timezone


class Tweet(db.Model):
    __tablename__ = 'tweets'

    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime,
                           default=lambda: datetime.now(timezone.utc))
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Связи
    likes = db.relationship('Like', backref='tweet', lazy=True,
                            cascade='all, delete-orphan')
    media = db.relationship('Media', secondary='tweet_media', lazy='subquery',
                            backref=db.backref('tweets', lazy=True))

    def __repr__(self):
        return f'<Tweet {self.id} by User {self.user_id}>'

    def to_dict(self):
        return {
            'id': self.id,
            'content': self.content,
            'attachments': [f"/media/{media.filename}" for media in
                            self.media],
            'author': {
            'id': self.author.id,
            'name': self.author.username
            },
            'likes': [{'user_id': like.user.id, 'name': like.user.username} for
                      like in self.likes],
            'created_at': self.created_at.isoformat()
        }


# Таблица для связи многие-ко-многим между Tweet и Media
tweet_media = db.Table('tweet_media',
                       db.Column('tweet_id', db.Integer,
                                 db.ForeignKey('tweets.id'), primary_key=True),
                       db.Column('media_id', db.Integer,
                                 db.ForeignKey('media.id'), primary_key=True)
                       )