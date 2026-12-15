class Book:

    def __init__(self, title, pages):
        self.title = title
        self.pages = pages
book = Book(input(), int(input()))
print(book.title, book.pages)
