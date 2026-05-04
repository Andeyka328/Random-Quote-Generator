import tkinter as tk
from tkinter import ttk, messagebox
import random
import json
import os

class QuoteApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Random Quote Generator")
        self.root.geometry("650x780")
        self.root.minsize(500, 600)

        # 1. Предопределённый список цитат
        self.quotes = [
            {"text": "Жизнь — это то, что с тобой происходит, пока ты строишь другие планы.", "author": "Джон Леннон", "topic": "Жизнь"},
            {"text": "Успех — это не конец, неудача — не конец: только мужество продолжать имеет значение.", "author": "Уинстон Черчилль", "topic": "Успех"},
            {"text": "Будь собой; прочие роли уже заняты.", "author": "Оскар Уайльд", "topic": "Личность"},
            {"text": "Образование — самое мощное оружие, которое вы можете использовать, чтобы изменить мир.", "author": "Нельсон Мандела", "topic": "Образование"},
            {"text": "Не бойтесь отказаться от хорошего, чтобы стремиться к великому.", "author": "Джон Д. Рокфеллер", "topic": "Успех"}
        ]

        self.history = []
        self.history_file = "quote_history.json"
        self._load_history()
        self._build_ui()

    def _build_ui(self):
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill=tk.BOTH, expand=True)

        # Текущая цитата
        self.current_lbl = ttk.Label(main, text="Нажмите кнопку, чтобы получить цитату", 
                                     wraplength=600, justify="center", font=("Segoe UI", 13, "bold"))
        self.current_lbl.pack(pady=10)

        ttk.Button(main, text="🎲 Сгенерировать цитату", command=self.generate_quote).pack(pady=5)

        # Добавление новой цитаты
        add_frame = ttk.LabelFrame(main, text="Добавить новую цитату", padding=8)
        add_frame.pack(fill=tk.X, pady=10)

        ttk.Label(add_frame, text="Текст:").grid(row=0, column=0, sticky="w")
        self.entry_text = ttk.Entry(add_frame, width=55)
        self.entry_text.grid(row=0, column=1, padx=5, pady=2)

        ttk.Label(add_frame, text="Автор:").grid(row=1, column=0, sticky="w")
        self.entry_author = ttk.Entry(add_frame, width=25)
        self.entry_author.grid(row=1, column=1, sticky="w", padx=5, pady=2)

        ttk.Label(add_frame, text="Тема:").grid(row=2, column=0, sticky="w")
        self.entry_topic = ttk.Entry(add_frame, width=25)
        self.entry_topic.grid(row=2, column=1, sticky="w", padx=5, pady=2)

        ttk.Button(add_frame, text="Добавить", command=self.add_new_quote).grid(row=3, column=0, columnspan=2, pady=5)

        # Фильтрация истории
        filter_frame = ttk.LabelFrame(main, text="Фильтр истории", padding=8)
        filter_frame.pack(fill=tk.X, pady=10)

        ttk.Label(filter_frame, text="Автор:").grid(row=0, column=0, sticky="w")
        self.filter_author = ttk.Entry(filter_frame, width=20)
        self.filter_author.grid(row=0, column=1, padx=5)

        ttk.Label(filter_frame, text="Тема:").grid(row=0, column=2, sticky="w")
        self.filter_topic = ttk.Entry(filter_frame, width=20)
        self.filter_topic.grid(row=0, column=3, padx=5)

        ttk.Button(filter_frame, text="Применить", command=self.filter_history).grid(row=0, column=4, padx=5)
        ttk.Button(filter_frame, text="Сброс", command=self._reset_filter).grid(row=0, column=5, padx=5)

        # История
        ttk.Label(main, text="📜 История генераций:").pack(anchor="w", pady=(5,0))
        hist_frame = ttk.Frame(main)
        hist_frame.pack(fill=tk.BOTH, expand=True)

        self.history_list = tk.Listbox(hist_frame, height=10, font=("Consolas", 10))
        scrollbar = ttk.Scrollbar(hist_frame, orient="vertical", command=self.history_list.yview)
        self.history_list.configure(yscrollcommand=scrollbar.set)

        self.history_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Нижние кнопки
        btn_bar = ttk.Frame(main)
        btn_bar.pack(fill=tk.X, pady=10)
        ttk.Button(btn_bar, text="💾 Сохранить историю", command=self.save_history).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_bar, text="🗑️ Очистить историю", command=self.clear_history).pack(side=tk.LEFT, padx=5)

        self._update_history_view()

    def generate_quote(self):
        if not self.quotes:
            messagebox.showinfo("Внимание", "Список цитат пуст. Добавьте новые.")
            return

        quote = random.choice(self.quotes)
        self.current_lbl.config(text=f"«{quote['text']}»\n— {quote['author']} [{quote['topic']}]")
        self.history.append(quote)
        self._update_history_view()
        self.save_history()

    def add_new_quote(self):
        text = self.entry_text.get().strip()
        author = self.entry_author.get().strip()
        topic = self.entry_topic.get().strip()

        # 6. Валидация: проверка на пустые строки
        if not all([text, author, topic]):
            messagebox.showwarning("Ошибка ввода", "Все поля должны быть заполнены!")
            return

        self.quotes.append({"text": text, "author": author, "topic": topic})
        messagebox.showinfo("Успех", "Цитата добавлена в пул генерации.")
        self.entry_text.delete(0, tk.END)
        self.entry_author.delete(0, tk.END)
        self.entry_topic.delete(0, tk.END)

    def filter_history(self):
        auth = self.filter_author.get().strip().lower()
        top = self.filter_topic.get().strip().lower()

        filtered = [q for q in self.history 
                    if (not auth or auth in q["author"].lower()) and (not top or top in q["topic"].lower())]
        self._update_history_view(filtered)

    def _reset_filter(self):
        self.filter_author.delete(0, tk.END)
        self.filter_topic.delete(0, tk.END)
        self._update_history_view()

    def _update_history_view(self, data=None):
        self.history_list.delete(0, tk.END)
        items = data if data is not None else self.history
        for q in items:
            self.history_list.insert(tk.END, f"[{q['topic']}] {q['text']} — {q['author']}")

    def save_history(self):
        try:
            with open(self.history_file, "w", encoding="utf-8") as f:
                json.dump(self.history, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить: {e}")

    def _load_history(self):
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, "r", encoding="utf-8") as f:
                    self.history = json.load(f)
            except Exception:
                self.history = []

    def clear_history(self):
        if messagebox.askyesno("Подтверждение", "Очистить историю генераций?"):
            self.history = []
            self._update_history_view()
            self.save_history()

if __name__ == "__main__":
    root = tk.Tk()
    app = QuoteApp(root)
    root.mainloop()