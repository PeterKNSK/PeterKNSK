

import json
import os

class Book:
    def __init__(self, title, author, genre, year, description="", is_read=False, is_favorite=False):
        self.title = title
        self.author = author
        self.genre = genre
        self.year = year
        self.description = description
        self.is_read = is_read
        self.is_favorite = is_favorite

    def __str__(self):
        read_status = "Прочитана" if self.is_read else "Не прочитана"
        fav_status = " | Избранное" if self.is_favorite else ""
        return f'"{self.title}" - {self.author} ({self.genre}, {self.year}). Статус: {read_status}{fav_status}'

    def to_dict(self):
        return {
            "title": self.title,
            "author": self.author,
            "genre": self.genre,
            "year": self.year,
            "description": self.description,
            "is_read": self.is_read,
            "is_favorite": self.is_favorite
        }

    @staticmethod
    def from_dict(data):
        return Book(
            data["title"],
            data["author"],
            data["genre"],
            data["year"],
            data.get("description", ""),
            data.get("is_read", False),
            data.get("is_favorite", False)
        )

class Library:
    def __init__(self, data_file="books.json"):
        self.data_file = data_file
        self.books = self.load_books()

    def load_books(self):
        if os.path.exists(self.data_file):
            with open(self.data_file, "r", encoding="utf-8") as f:
                try:
                    data = json.load(f)
                    return [Book.from_dict(book_data) for book_data in data]
                except json.JSONDecodeError:
                    print(f"Ошибка при чтении файла {self.data_file}. Файл поврежден или пуст. Начинаем с пустой библиотеки.")
                    return []
        else:
            print(f"Файл данных {self.data_file} не найден. Начинаем с пустой библиотеки.")
            return []

    def save_books(self):
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump([book.to_dict() for book in self.books], f, ensure_ascii=False, indent=4)
        except IOError as e:
            print(f"Ошибка при сохранении данных в файл {self.data_file}: {e}")

    def add_book(self, book):
        self.books.append(book)
        self.save_books()
        print(f"Книга '{book.title}' успешно добавлена.")

    def display_books(self, sort_by="title", genre_filter=None, status_filter=None):
        if not self.books:
            print("Ваша библиотека пуста.")
            return

        displayed = list(self.books)

        # Фильтрация
        if genre_filter:
            displayed = [book for book in displayed if book.genre.lower() == genre_filter.lower()]
        if status_filter:
            if status_filter.lower() == "прочитана":
                displayed = [book for book in displayed if book.is_read]
            elif status_filter.lower() == "не прочитана":
                displayed = [book for book in displayed if not book.is_read]

        # Сортировка
        if sort_by == "title":
            displayed.sort(key=lambda book: book.title.lower())
        elif sort_by == "author":
            displayed.sort(key=lambda book: book.author.lower())
        elif sort_by == "year":
            displayed.sort(key=lambda book: book.year)

        if not displayed and (genre_filter or status_filter):
            print("Нет книг, соответствующих вашим фильтрам.")
            return

        print("\n--- Список книг ---")
        for i, book in enumerate(displayed):
            print(f"{i+1}. {book}")
        print("-----------------\n")

    def add_to_favorites(self, book_title):
        found_book = self.find_book_by_title(book_title)
        if found_book:
            found_book.is_favorite = True
            self.save_books()
            print(f"Книга '{book_title}' добавлена в избранное.")
        else:
            print(f"Книга с названием '{book_title}' не найдена.")

    def remove_from_favorites(self, book_title):
        found_book = self.find_book_by_title(book_title)
        if found_book:
            found_book.is_favorite = False
            self.save_books()
            print(f"Книга '{book_title}' удалена из избранного.")
        else:
            print(f"Книга с названием '{book_title}' не найдена.")

    def change_read_status(self, book_title, status): 
        found_book = self.find_book_by_title(book_title)
        if found_book:
            if status.lower() == "прочитана":
                found_book.is_read = True
            elif status.lower() == "не прочитана":
                found_book.is_read = False
            else:
                print("Неверный статус. Укажите 'прочитана' или 'не прочитана'.")
                return
            self.save_books()
            print(f"Статус книги '{book_title}' изменен на '{status}'.")
        else:
            print(f"Книга с названием '{book_title}' не найдена.")

    def display_favorite_books(self):
        favorite_books = [book for book in self.books if book.is_favorite]
        if not favorite_books:
            print("В избранном пока нет книг.")
            return

        print("\n--- Избранные книги ---")
        # Сортировка избранных книг по названию для удобства
        favorite_books.sort(key=lambda book: book.title.lower())
        for i, book in enumerate(favorite_books):
            print(f"{i+1}. {book}")
        print("----------------------\n")

    def delete_book(self, book_title):
        initial_count = len(self.books)
        self.books = [book for book in self.books if book.title.lower() != book_title.lower()]
        if len(self.books) < initial_count:
            self.save_books()
            print(f"Книга '{book_title}' успешно удалена.")
        else:
            print(f"Книга с названием '{book_title}' не найдена.")

    def search_books(self, keyword):
        results = []
        keyword_lower = keyword.lower()
        for book in self.books:
            if (keyword_lower in book.title.lower() or
                keyword_lower in book.author.lower() or
                keyword_lower in book.description.lower()):
                results.append(book)

        if not results:
            print(f"Книг по ключевому слову '{keyword}' не найдено.")
            return

        print(f"\n--- Результаты поиска по '{keyword}' ---")
        for i, book in enumerate(results):
            print(f"{i+1}. {book}")
        print("---------------------------------------\n")

    def find_book_by_title(self, title):
        for book in self.books:
            if book.title.lower() == title.lower():
                return book
        return None

def display_menu():
    print("\n--- T-Библиотека ---")
    print("1. Добавить книгу")
    print("2. Просмотреть все книги")
    print("3. Добавить книгу в избранное")
    print("4. Удалить книгу из избранного")
    print("5. Изменить статус книги (прочитана/не прочитана)")
    print("6. Просмотреть избранные книги")
    print("7. Удалить книгу из библиотеки")
    print("8. Поиск книги")
    print("0. Выход")
    print("--------------------")

def main():
    library = Library() # Автоматически загрузит данные из books.json

    while True:
        display_menu()
        choice = input("Выберите действие: ")

        if choice == '1':
            title = input("Введите название книги: ")
            author = input("Введите автора книги: ")
            genre = input("Введите жанр книги: ")
            while True:
                try:
                    year = int(input("Введите год издания: "))
                    break
                except ValueError:
                    print("Год издания должен быть числом.")
            description = input("Введите краткое описание (необязательно, нажмите Enter для пропуска): ")
            library.add_book(Book(title, author, genre, year, description))

        elif choice == '2':
            print("\n--- Опции просмотра ---")
            print("1. Без сортировки/фильтрации")
            print("2. Сортировать:")
            print("   a. По названию")
            print("   b. По автору")
            print("   c. По году издания")
            print("3. Фильтровать:")
            print("   d. По жанру")
            print("   e. По статусу (прочитана/не прочитана)")
            print("Введите ваш выбор (например, 'a' для сортировки по названию, 'd' для фильтрации по жанру, 'a,d' для комбинации):")

            view_choice_input = input("Ваш выбор: ").lower().replace(" ", "")
            view_choices = view_choice_input.split(',') if view_choice_input else []

            sort_by = "title"
            genre_filter = None
            status_filter = None

            for vc in view_choices:
                if vc == 'a':
                    sort_by = "title"
                elif vc == 'b':
                    sort_by = "author"
                elif vc == 'c':
                    sort_by = "year"
                elif vc == 'd':
                    genre_filter = input("Введите жанр для фильтрации: ")
                elif vc == 'e':
                    status_filter = input("Введите статус для фильтрации ('прочитана' или 'не прочитана'): ")

            library.display_books(sort_by=sort_by, genre_filter=genre_filter, status_filter=status_filter)

        elif choice == '3':
            title = input("Введите название книги для добавления в избранное: ")
            library.add_to_favorites(title)

        elif choice == '4':
            title = input("Введите название книги для удаления из избранного: ")
            library.remove_from_favorites(title)

        elif choice == '5':
            title = input("Введите название книги для изменения статуса: ")
            status = input("Введите новый статус ('прочитана' или 'не прочитана'): ")
            library.change_read_status(title, status)

        elif choice == '6':
            library.display_favorite_books()

        elif choice == '7':
            title = input("Введите название книги для удаления из библиотеки: ")
            library.delete_book(title)

        elif choice == '8':
            keyword = input("Введите ключевое слово для поиска: ")
            library.search_books(keyword)

        elif choice == '0':
            print("Спасибо за использование T-Библиотеки! Данные сохранены.")
            break

        else:
            print("Неверный выбор. Пожалуйста, попробуйте снова.")

if __name__ == "__main__":
    main()
