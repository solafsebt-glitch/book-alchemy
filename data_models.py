import uuid
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def generate_uuid() -> str:
    """Generate a unique string UUID for primary keys."""
    return str(uuid.uuid4())


class Author(db.Model):
    __tablename__ = 'authors'

    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    name = db.Column(db.String(120), nullable=False)
    birth_date = db.Column(db.String(50), nullable=True)
    date_of_death = db.Column(db.String(50), nullable=True)

    books = db.relationship('Book', backref='author', lazy=True)

    def __repr__(self):
        return f"<Author id={self.id!r} name={self.name!r}>"

    def __str__(self):
        return self.name


class Book(db.Model):
    __tablename__ = 'books'

    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    isbn = db.Column(db.String(20), unique=True, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    publication_year = db.Column(db.Integer, nullable=True)
    author_id = db.Column(db.String(36), db.ForeignKey('authors.id'), nullable=False)

    def __repr__(self):
        return f"<Book id={self.id!r} title={self.title!r}>"

    def __str__(self):
        return self.title