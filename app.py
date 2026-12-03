import os
from flask import Flask, render_template, request, redirect, url_for, flash
from data_models import db, Author, Book

app = Flask(__name__)
app.secret_key = 'dev-secret-key-change-in-production'

basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(basedir, 'data', 'library.sqlite')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)


@app.route('/')
def home():
    sort_by = request.args.get('sort', 'title')
    search_query = request.args.get('q', '').strip()

    query = Book.query.join(Author)

    if search_query:
        query = query.filter(Book.title.ilike(f"%{search_query}%"))

    if sort_by == 'author':
        books = query.order_by(Author.name.asc(), Book.title.asc()).all()
    else:
        sort_by = 'title'
        books = query.order_by(Book.title.asc()).all()

    return render_template(
        'home.html',
        books=books,
        current_sort=sort_by,
        search_query=search_query
    )


@app.route('/add_author', methods=['GET', 'POST'])
def add_author():
    message = None

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        birth_date = request.form.get('birthdate', '').strip() or None
        date_of_death = request.form.get('date_of_death', '').strip() or None

        if name:
            new_author = Author(
                name=name,
                birth_date=birth_date,
                date_of_death=date_of_death
            )
            db.session.add(new_author)
            db.session.commit()
            message = f"Author '{name}' added successfully!"

    return render_template('add_author.html', message=message)


@app.route('/add_book', methods=['GET', 'POST'])
def add_book():
    message = None
    authors = Author.query.order_by(Author.name.asc()).all()

    if request.method == 'POST':
        isbn = request.form.get('isbn', '').strip()
        title = request.form.get('title', '').strip()
        publication_year_raw = request.form.get('publication_year', '').strip()
        author_id = request.form.get('author_id', '').strip()

        publication_year = int(publication_year_raw) if publication_year_raw.isdigit() else None

        if isbn and title and author_id:
            new_book = Book(
                isbn=isbn,
                title=title,
                publication_year=publication_year,
                author_id=author_id
            )
            db.session.add(new_book)
            db.session.commit()
            message = f"Book '{title}' added successfully!"

    return render_template('add_book.html', authors=authors, message=message)


@app.route('/book/<string:book_id>/delete', methods=['POST'])
def delete_book(book_id):
    book = Book.query.get_or_404(book_id)
    book_title = book.title
    author = book.author

    db.session.delete(book)
    db.session.flush()

    author_deleted = False
    if author and Book.query.filter_by(author_id=author.id).count() == 0:
        db.session.delete(author)
        author_deleted = True

    db.session.commit()

    if author_deleted:
        flash(f"Book '{book_title}' and author '{author.name}' (no remaining books) were deleted successfully.")
    else:
        flash(f"Book '{book_title}' was deleted successfully.")

    return redirect(url_for('home'))


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5002, debug=True)