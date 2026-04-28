import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

class BookTrackerApp:
    def __init__(self, master):
        self.master = master
        master.title("Book Tracker")
        master.geometry("800x600")

        # Данные
        self.books = []
        self.filename = "books.json"
        self.load_data()

        # --- ВЕРХНЯЯ ПАНЕЛЬ (ФИЛЬТРЫ) ---
        filter_frame = tk.LabelFrame(master, text="Фильтры", padx=5, pady=5)
        filter_frame.pack(fill=tk.X, padx=10, pady=5)

        # Фильтр по жанру
        tk.Label(filter_frame, text="Жанр:").grid(row=0, column=0, sticky=tk.W)
        self.genre_var = tk.StringVar()
        self.genre_combobox = ttk.Combobox(filter_frame, textvariable=self.genre_var, state='readonly')
        self.genre_combobox.grid(row=0, column=1, sticky=tk.W)
        self.update_genre_list()

        # Фильтр по страницам
        tk.Label(filter_frame, text="Страницы >=").grid(row=0, column=2, sticky=tk.W)
        self.pages_var = tk.StringVar()
        self.pages_entry = tk.Entry(filter_frame, textvariable=self.pages_var, width=8)
        self.pages_entry.grid(row=0, column=3, sticky=tk.W)

        tk.Button(filter_frame, text="Применить фильтр", command=self.apply_filter).grid(row=0, column=4, padx=5)

        # --- ЦЕНТРАЛЬНАЯ ЧАСТЬ (ТАБЛИЦА) ---
        self.tree_frame = tk.Frame(master)
        self.tree_frame.pack(fill=tk.BOTH, expand=True, padx=10)

        self.columns = ("title", "author", "genre", "pages")
        self.tree = ttk.Treeview(self.tree_frame, columns=self.columns, show="headings")

        for col in self.columns:
            self.tree.heading(col, text=col.capitalize())
            self.tree.column(col, width=150)

        self.tree.pack(fill=tk.BOTH, expand=True)

        # --- НИЖНЯЯ ПАНЕЛЬ (ДОБАВЛЕНИЕ КНИГИ) ---
        form_frame = tk.LabelFrame(master, text="Добавить новую книгу", padx=10, pady=10)
        form_frame.pack(fill=tk.X, padx=10, pady=10)

        # Поля ввода
        self.title_var = tk.StringVar()
        self.author_var = tk.StringVar()
        self.genre_var_add = tk.StringVar()
        self.pages_var_add = tk.StringVar()

        tk.Label(form_frame, text="Название:").grid(row=0, column=0, sticky=tk.E)
        tk.Entry(form_frame, textvariable=self.title_var).grid(row=0, column=1, sticky=tk.W+tk.E)

        tk.Label(form_frame, text="Автор:").grid(row=1, column=0, sticky=tk.E)
        tk.Entry(form_frame, textvariable=self.author_var).grid(row=1, column=1, sticky=tk.W+tk.E)

        tk.Label(form_frame, text="Жанр:").grid(row=2, column=0, sticky=tk.E)
        self.genre_combobox_add = ttk.Combobox(form_frame, textvariable=self.genre_var_add,
                                               values=list(set([b['genre'] for b in self.books])), state='normal')
        self.genre_combobox_add.grid(row=2, column=1, sticky=tk.W+tk.E)

        tk.Label(form_frame, text="Страниц:").grid(row=3, column=0, sticky=tk.E)
        tk.Entry(form_frame, textvariable=self.pages_var_add).grid(row=3, column=1, sticky=tk.W+tk.E)

        # Кнопка добавления
        tk.Button(form_frame, text="Добавить книгу", command=self.add_book).grid(row=4, columnspan=2)

        # Кнопки управления данными
        button_frame = tk.Frame(master)
        button_frame.pack(pady=5)

        tk.Button(button_frame, text="Сохранить в JSON", command=self.save_data).pack(side=tk.LEFT)
        
    def load_data(self):
         if os.path.exists(self.filename):
            with open(self.filename, 'r', encoding='utf-8') as f:
                try:
                    self.books = json.load(f)
                except json.JSONDecodeError:
                    self.books = []
                    messagebox.showwarning("Ошибка", "Файл JSON поврежден. Создан новый список.")
         else:
            self.books = []
            messagebox.showinfo("Информация", "Файл данных не найден. Создан новый список.")
         self.refresh_table()

    def save_data(self):
         with open(self.filename, 'w', encoding='utf-8') as f:
            json.dump(self.books, f, ensure_ascii=False, indent=4)
         messagebox.showinfo("Успех", "Данные успешно сохранены в books.json")

    def add_book(self):
         title = self.title_var.get().strip()
         author = self.author_var.get().strip()
         genre = self.genre_var_add.get().strip()
         pages_str = self.pages_var_add.get().strip()

         if not title or not author or not genre or not pages_str:
             messagebox.showerror("Ошибка", "Все поля должны быть заполнены!")
             return

         if not pages_str.isdigit():
             messagebox.showerror("Ошибка", "Количество страниц должно быть числом!")
             return

         pages = int(pages_str)
         book = {"title": title, "author": author, "genre": genre.upper(), "pages": pages}
         self.books.append(book)
         
         self.refresh_table()
         self.update_genre_list()
         
         # Очистка полей после добавления
         self.title_var.set("")
         self.author_var.set("")
         self.genre_var_add.set("")
         self.pages_var_add.set("")

    def refresh_table(self):
         for i in self.tree.get_children():
             self.tree.delete(i)
         
         for book in self.books:
             self.tree.insert("", "end", values=(book['title'], book['author'], book['genre'], book['pages']))

    def apply_filter(self):
         selected_genre = self.genre_var.get()
         try:
             min_pages = int(self.pages_var.get()) if self.pages_var.get() else 0
         except ValueError:
             min_pages = 0

         filtered_books = [b for b in self.books if (not selected_genre or b['genre'] == selected_genre) and b['pages'] >= min_pages]
         
         self.refresh_table(filtered_books)

    def update_genre_list(self):
         genres = sorted(list(set([b['genre'] for b in self.books])))
         current_val = self.genre_combobox.get()
         
         self.genre_combobox['values'] = genres
         if current_val in genres:
             self.genre_combobox.set(current_val)
             
         current_val_add = self.genre_var_add.get()
         self.genre_combobox_add['values'] = genres + [""] # Добавляем пустую строку для нового жанра
         if current_val_add in genres or current_val_add == "":
             self.genre_combobox_add.set(current_val_add)


if __name__ == "__main__":
    root = tk.Tk()
    app = BookTrackerApp(root)
    root.mainloop()
