import tkinter as tk # Создание графического интерфейса
from tkinter import ttk, messagebox, simpledialog # добавление виджетов и диалогов
import psycopg2 # Подключение к базе данных
import sys # системные функции

class Database: # Описание структуры для взаимодействия с базой данных
    def __init__(self): # Создание нового объекта для инициализации
        try:
            self.conn = psycopg2.connect(
                host="localhost",
                database="electronics_store",
                user="postgres",
                password="123456",
                port="5432"
            )
            self.cursor = self.conn.cursor()
            print(" Подключение к PostgreSQL 17 выполенно")

        except Exception as a:
            messagebox.showerror("Ошибка",
                                 f"Не могу подключиться к PostgreSQL!\n\n"
                                 f"Ошибка: {str(a)}\n\n"
                                 "Проверьте:\n"
                                 "1. Запущен ли PostgreSQL\n"
                                 "2. Правильный ли пароль\n"
                                 "3. Существует ли база 'electronics_store'")
            sys.exit()

    def query(self, sql, params=None):
        try:
            self.cursor.execute(sql, params or ())
            if sql.strip().upper().startswith('SELECT'):
                return self.cursor.fetchall()
            self.conn.commit()
            return True
        except Exception as a:
            print(f"SQL ошибка: {a}")
            return False



class LoginWindow:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Вход в систему")
        self.window.geometry("300x200")

        tk.Label(self.window, text="Авторизация", font=("Arial", 14)).pack(
            padx=10, pady=20 #отступы
        )

        (tk.Label(
            self.window,
            text="Логин:").
         pack())
        #Поле ввода для логина
        self.login_entry = tk.Entry(
            self.window,
            width=25
        )
        self.login_entry.pack(pady=7)
        self.login_entry.insert(
            0, "admin"
        )

        (tk.Label(
            self.window,
            text="Пароль:"). # Поле пароля
         pack())
        self.password_entry = tk.Entry(self.window, width=30, show="*")
        self.password_entry.pack(pady=5)
        self.password_entry.insert(0, "admin")

        tk.Button(self.window, text="Войти", width=15,
                  command=self.login).pack(pady=10)
        tk.Button(self.window, text="Выход", width=15,
                  command=self.window.quit).pack()

        self.window.bind('<Return>', lambda event: self.login())

    def login(self): # обновление метода
        login = self.login_entry.get(

        ) # взял текст из поля ввода
        password = self.password_entry.get()

        if login == "admin" and password == "admin":
            self.window.destroy()
            main_app = MainApp()
            main_app.run()


    def run(self):
        self.window.mainloop()



class MainApp:
    def __init__(self):
        self.db = Database()
        self.window = tk.Tk()
        self.window.title("Магазин бытовой техники")
        self.window.geometry("900x600")

        self.status = tk.Label(self.window, text="Готово", bd=1, relief=tk.SUNKEN, anchor=tk.W)
        self.status.pack(side=tk.BOTTOM, fill=tk.X)

        self.notebook = ttk.Notebook(self.window)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self.create_tab1()
        self.create_tab2()
        self.create_tab3()
        self.create_tab4()

        self.load_products()

    def create_tab1(self):
        """Вкладка товаров"""
        frame = tk.Frame(self.notebook)
        self.notebook.add(frame, text="Товары")

        toolbar = tk.Frame(frame) #Создаем панель инструментов
        toolbar.pack(
            fill=tk.X,
            padx=5,
            pady=5
        )

        (tk.Button(
            toolbar,
            text="Обновить страницу",
            command=self.load_products).
         pack(side=tk.LEFT, padx=2)) # кнопка обновления данных
        (tk.Button(toolbar,
                  text="Добавить товар",
                  command=self.add_product).
         pack(side=tk.LEFT,
              padx=2)) # кнопка добавление данных

        (tk.Label(toolbar,
                 text="Поиск товара:").
         pack(side=tk.LEFT,
              padx=(20, 5))) #добавление поиска
        self.search_entry = tk.Entry(toolbar, width=30)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        self.search_entry.bind('<KeyRelease>', lambda e: self.search_products())

        self.tree1 = ttk.Treeview(frame, columns=("ID", "Название", "Цена", "Остаток"), show="headings")
        self.tree1.heading("ID", text="ID")
        self.tree1.heading("Название", text="Название")
        self.tree1.heading("Цена", text="Цена")
        self.tree1.heading("Остаток", text="Остаток")

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.tree1.yview)

        self.tree1.pack(side=tk.LEFT, fill=tk.BOTH, expand=True); scrollbar.pack(side=tk.RIGHT, fill=tk.Y) # Размещение таблицы и скрола

    def create_tab2(self):
        """Вкладка продаж"""
        frame = tk.Frame(self.notebook)
        self.notebook.add(frame, text="Продажи")

        tk.Label(frame, text="Оформление продажи", font=("Arial", 12)).pack(pady=10)

        tk.Label(frame, text="Товар:").pack()
        self.product_combo = ttk.Combobox(frame, width=50, state="readonly")
        self.product_combo.pack(pady=5)

        tk.Label(frame, text="Количество:").pack()
        self.quantity_spin = tk.Spinbox(frame, from_=1, to=100, width=10)
        self.quantity_spin.pack(pady=5)

        tk.Button(frame, text="Оформить продажу", command=self.make_sale).pack(pady=20)

    def create_tab3(self):
        """Вкладка состава заказа"""
        frame = tk.Frame(self.notebook)
        self.notebook.add(frame, text="Состав заказа")

        tk.Label(frame, text="ID заказа:", font=("Arial", 12)).pack(pady=10)
        self.order_id_entry = tk.Entry(frame, width=30)
        self.order_id_entry.pack(pady=5)

        tk.Button(frame, text="Загрузить", command=self.load_order).pack(pady=10)

        self.tree3 = ttk.Treeview(frame, columns=("Товар", "Кол-во", "Цена", "Сумма"), show="headings")
        for col in ("Товар", "Кол-во", "Цена", "Сумма"):
            self.tree3.heading(col, text=col)

        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.tree3.yview)
        self.tree3.configure(yscrollcommand=scrollbar.set)

        self.tree3.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.order_total = tk.Label(frame, text="Общая сумма: 0.00 руб.", font=("Arial", 12, "bold"))
        self.order_total.pack(pady=10)

    def create_tab4(self):
        """Вкладка отчетов"""
        frame = tk.Frame(self.notebook)
        self.notebook.add(frame, text="Отчеты")

        tk.Button(frame, text="Остатки товаров", width=20,
                  command=self.report_stock).pack(pady=10)
        tk.Button(frame, text="Продажи за неделю", width=20,
                  command=self.report_sales).pack(pady=10)

        self.report_text = tk.Text(frame, wrap=tk.WORD, height=20, width=80)
        scrollbar = tk.Scrollbar(frame, command=self.report_text.yview)
        self.report_text.config(yscrollcommand=scrollbar.set)

        self.report_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=10)

    def load_products(self):
        """Загрузка товаров"""
        for item in self.tree1.get_children():
            self.tree1.delete(item)

        try:
            result = self.db.query("""
                SELECT p.id_product, p.product_name, p.base_price, s.quantity
                FROM product p
                JOIN stock s ON p.id_product = s.product_id
                ORDER BY p.product_name
                LIMIT 50
            """)

            for row in result:
                self.tree1.insert("", tk.END, values=row)

            self.status.config(text=f"Загружено товаров: {len(result)}")
            self.update_product_combo()

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить товары: {e}")

    def update_product_combo(self):
        """Обновление списка товаров для продажи"""
        try:
            result = self.db.query("""
                SELECT id_product, product_name, base_price 
                FROM product 
                ORDER BY product_name
                LIMIT 20
            """)

            self.product_combo['values'] = [f"{r[1]} ({r[2]} руб.)" for r in result]
            if result:
                self.product_combo.current(0)

        except Exception as e:
            print(f"Ошибка обновления комбобокса: {e}")

    def search_products(self):
        """Поиск товаров"""
        search = self.search_entry.get()
        if not search:
            self.load_products()
            return

        for item in self.tree1.get_children():
            self.tree1.delete(item)

        try:
            result = self.db.query("""
                SELECT p.id_product, p.product_name, p.base_price, s.quantity
                FROM product p
                JOIN stock s ON p.id_product = s.product_id
                WHERE p.product_name ILIKE %s
                ORDER BY p.product_name
            """, (f"%{search}%",))

            for row in result:
                self.tree1.insert("", tk.END, values=row)

        except Exception as e:
            print(f"Ошибка поиска: {e}")

    def make_sale(self):
        """Оформление продажи"""
        try:
            product_id = simpledialog.askinteger("ID товара",
                                                 "Введите ID товара (смотрите во вкладке 'Товары'):")

            if not product_id:
                return

            quantity = int(self.quantity_spin.get())

            result = self.db.query("SELECT base_price FROM product WHERE id_product = %s", (product_id,))
            if not result:
                messagebox.showerror("Ошибка", "Товар не найден")
                return

            price = result[0][0]
            total = price * quantity

            self.db.query("""
                INSERT INTO sale (total_amount, final_amount) 
                VALUES (%s, %s) RETURNING id_sale
            """, (total, total))

            sale_id = self.db.cursor.fetchone()[0]

            self.db.query("""
                INSERT INTO sale_item (sale_id, product_id, quantity, selling_price)
                VALUES (%s, %s, %s, %s)
            """, (sale_id, product_id, quantity, price))

            messagebox.showinfo("Успех", f"Продажа №{sale_id} оформлена на {total:.2f} руб.")

            # ВАЖНО: Обновляем таблицу товаров
            self.load_products()

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось оформить продажу: {e}")

    def load_order(self):
        """Загрузка состава заказа"""
        order_id = self.order_id_entry.get()
        if not order_id:
            messagebox.showwarning("Внимание", "Введите ID заказа")
            return

        for item in self.tree3.get_children():
            self.tree3.delete(item)

        try:
            result = self.db.query("""
                SELECT p.product_name, si.quantity, si.selling_price,
                       si.quantity * si.selling_price as total
                FROM sale_item si
                JOIN product p ON si.product_id = p.id_product
                WHERE si.sale_id = %s
            """, (order_id,))

            if not result:
                messagebox.showerror("Ошибка", "Заказ не найден")
                return

            total_sum = 0
            for row in result:
                self.tree3.insert("", tk.END, values=row)
                total_sum += row[3]

            self.order_total.config(text=f"Общая сумма: {total_sum:.2f} руб.")

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить заказ: {e}")

    def report_stock(self):
        """Отчет по остаткам"""
        try:
            result = self.db.query("""
                SELECT p.product_name, s.quantity, p.base_price,
                       CASE 
                           WHEN s.quantity = 0 THEN 'НЕТ В НАЛИЧИИ'
                           WHEN s.quantity <= 5 THEN 'МАЛО'
                           ELSE 'В НАЛИЧИИ'
                       END as status
                FROM stock s
                JOIN product p ON s.product_id = p.id_product
                ORDER BY s.quantity ASC
            """)

            report = "ОТЧЕТ ПО ОСТАТКАМ ТОВАРОВ\n"
            report += "=" * 50 + "\n\n"

            for row in result:
                report += f"{row[0]}\n"
                report += f"  Остаток: {row[1]} шт.\n"
                report += f"  Цена: {row[2]} руб.\n"
                report += f"  Статус: {row[3]}\n\n"

            self.report_text.delete(1.0, tk.END)
            self.report_text.insert(1.0, report)

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сгенерировать отчет: {e}")

    def report_sales(self):
        """Отчет по продажам"""
        try:
            result = self.db.query("""
                SELECT DATE(sale_date) as date, 
                       COUNT(*) as count,
                       SUM(final_amount) as total
                FROM sale
                WHERE sale_date >= CURRENT_DATE - INTERVAL '7 days'
                GROUP BY DATE(sale_date)
                ORDER BY date DESC
            """)

            report = "ОТЧЕТ ПО ПРОДАЖАМ ЗА НЕДЕЛЮ\n"
            report += "=" * 50 + "\n\n"

            for row in result:
                report += f"Дата: {row[0]}\n"
                report += f"  Продаж: {row[1]}\n"
                report += f"  Сумма: {row[2]:.2f} руб.\n\n"

            self.report_text.delete(1.0, tk.END)
            self.report_text.insert(1.0, report)

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сгенерировать отчет: {e}")

    def add_product(self):
        """Добавление товара"""
        name = simpledialog.askstring("Название", "Введите название товара:")
        if not name:
            return

        price = simpledialog.askfloat("Цена", "Введите цену товара:")
        if not price:
            return

        try:
            # Добавляем товар
            self.db.query("""
                INSERT INTO product (product_name, category_id, base_price)
                VALUES (%s, 1, %s)
            """, (name, price))

            # Получаем ID добавленного товара
            result = self.db.query(
                "SELECT id_product FROM product WHERE product_name = %s ORDER BY id_product DESC LIMIT 1", (name,))
            if result:
                product_id = result[0][0]
                # Добавляем запись в stock
                self.db.query("INSERT INTO stock (product_id, quantity) VALUES (%s, 0)", (product_id,))

            messagebox.showinfo("Успех", "Товар добавлен")

            # ВАЖНО: Обновляем таблицу
            self.load_products()

        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось добавить товар: {e}")

    def run(self):
        self.window.mainloop()


# ================== ЗАПУСК ==================
if __name__ == "__main__":
    try:
        conn = psycopg2.connect(
            host="localhost",
            database="electronics_store",
            user="postgres",
            password="123456",
            port="5432"
        )
        print(" Тест подключения: УСПЕШНО!")
        conn.close()
    except Exception as e:
        print(f" Тест подключения: ОШИБКА - {e}")
        input("Нажмите Enter для выхода...")
        sys.exit()

    login = LoginWindow()
    login.run()

