from app.extensions import db
from datetime import datetime, timezone


class Like(db.Model):
    __tablename__ = 'likes'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    tweet_id = db.Column(db.Integer, db.ForeignKey('tweets.id'),
                         nullable=False)
    created_at = db.Column(db.DateTime,
                           default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        db.UniqueConstraint('user_id', 'tweet_id', name='unique_like'),)

    def __repr__(self):
        return f'<Like User {self.user_id} on Tweet {self.tweet_id}>'