from app.extensions import db
from datetime import datetime, timezone


class Follow(db.Model):
    __tablename__ = 'follows'

    id = db.Column(db.Integer, primary_key=True)
    follower_id = db.Column(db.Integer, db.ForeignKey('users.id'),
                            nullable=False)  # Кто подписывается
    followed_id = db.Column(db.Integer, db.ForeignKey('users.id'),
                            nullable=False)  # На кого подписывается
    created_at = db.Column(db.DateTime,
                           default=lambda: datetime.now(timezone.utc))

    __table_args__ = (db.UniqueConstraint('follower_id', 'followed_id',
                                          name='unique_follow'),)

    def __repr__(self):
        return f'<Follow {self.follower_id} -> {self.followed_id}>'