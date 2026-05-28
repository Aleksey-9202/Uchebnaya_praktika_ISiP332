import json
import os
from tkinter import *
from tkinter import ttk, messagebox, filedialog, simpledialog
from datetime import datetime
import xml.etree.ElementTree as ET  # Для работы с XML

ORDERS_DB = "orders_db.json"  # Имя файла базы данных
EXPORT_XML = "export.xml"      # Имя файла для экспорта

# Класс для работы с базой данных заявок
class OrdersDatabase:
    def __init__(self):
        self.orders_db = self.load_ordersDB()
    
    def load_ordersDB(self):
        # Загружаем данные из файла или создаем новый, если не существует
        if not os.path.exists(ORDERS_DB):
            with open(ORDERS_DB, 'w', encoding='utf-8') as f:
                json.dump({}, f, ensure_ascii=False, indent=4)
            return {}
        
        try:
            with open(ORDERS_DB, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, Exception):
            print("Ошибка чтения файла...")
            return {}
    
    def save_orders(self):
        # Сохраняем данные в файл
        with open(ORDERS_DB, "w", encoding="utf-8") as f:
            json.dump(self.orders_db, f, ensure_ascii=False, indent=4)

    def add_order(self, order_id, client, device, problem, cena):
        # Добавляем новую заявку
        if order_id in self.orders_db:
            raise ValueError("Заказ с таким ID уже существует")
        
        self.orders_db[order_id] = {
            "client": client,
            "device": device,
            "problem": problem,
            "status": "Новая заявка",
            "cena": cena,
            "create_datetime": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        self.save_orders()  # Сохраняем изменения

    def update_order(self, order_id, data):
        # Обновляем существующую заявку
        if order_id not in self.orders_db:
            raise KeyError("Заказ с таким ID не найден")
        
        self.orders_db[order_id].update(data)
        self.save_orders()  # Сохраняем изменения

    def delete_order(self, order_id):
        # Удаляем заявку
        if order_id not in self.orders_db:
            messagebox.showwarning("Ошибка", "Заявка с таким ID не найдена!")
            return
        
        # Исправленная логика удаления
        del self.orders_db[order_id]
        self.save_orders()  # Сохраняем изменения

    def get_all_orders(self):
        return self.orders_db

    def export_to_xml(self):
        # Метод экспорта данных в XML
        root = ET.Element("Orders")
        
        for order_id, details in self.orders_db.items():
            order_element = ET.SubElement(root, "Order")
            ET.SubElement(order_element, "ID").text = order_id
            ET.SubElement(order_element, "Client").text = details["client"]
            ET.SubElement(order_element, "Device").text = details["device"]
            ET.SubElement(order_element, "Problem").text = details["problem"]
            ET.SubElement(order_element, "Status").text = details["status"]
            ET.SubElement(order_element, "Price").text = str(details["cena"])
            ET.SubElement(order_element, "CreateDateTime").text = details["create_datetime"]
        
        tree = ET.ElementTree(root)
        tree.write(EXPORT_XML, encoding="utf-8", xml_declaration=True)
        messagebox.showinfo("Экспорт завершен", f"Данные успешно экспортированы в файл {EXPORT_XML}")


# Класс окна редактирования заявки
class EditOrderWindow(Toplevel):
    def __init__(self, master, db, order_id=None):
        super().__init__(master)
        self.db = db
        self.order_id = order_id
        self.configure(bg="#2B3856")  # Темно-синий фон
        
        # Рамка для группировки элементов
        frame = Frame(self, bg="#2B3856")
        frame.pack(padx=10, pady=10)
        
        # Элементы интерфейса
        Label(frame, text="Ф.И.О.*:", font=("Arial", 10), fg="white", bg="#2B3856").grid(row=0, column=0, sticky=E)
        self.client_entry = Entry(frame, width=30, bg="#EAECEE")
        self.client_entry.grid(row=0, column=1, pady=5)
        
        Label(frame, text="Устройство*:", font=("Arial", 10), fg="white", bg="#2B3856").grid(row=1, column=0, sticky=E)
        self.device_entry = Entry(frame, width=30, bg="#EAECEE")
        self.device_entry.grid(row=1, column=1, pady=5)
        
        Label(frame, text="Проблема:", font=("Arial", 10), fg="white", bg="#2B3856").grid(row=2, column=0, sticky=E)
        self.problem_entry = Entry(frame, width=30, bg="#EAECEE")
        self.problem_entry.grid(row=2, column=1, pady=5)
        
        Label(frame, text="Статус:", font=("Arial", 10), fg="white", bg="#2B3856").grid(row=3, column=0, sticky=E)
        # Используем Combobox вместо OptionMenu
        self.status_combobox = ttk.Combobox(frame, values=[
            "Новая заявка",
            "Диагностика выполнена",
            "В ремонте",
            "Готово к выдаче",
            "Закрыто"
        ], state="readonly")
        self.status_combobox.grid(row=3, column=1, pady=5)
        
        Label(frame, text="Цена:", font=("Arial", 10), fg="white", bg="#2B3856").grid(row=4, column=0, sticky=E)
        self.price_entry = Entry(frame, width=30, bg="#EAECEE")
        self.price_entry.grid(row=4, column=1, pady=5)
        
        Button(frame, text="Сохранить", command=self.save_order, font=("Arial", 10), bg="#4CAF50", fg="white").grid(row=5, columnspan=2, pady=10)
        
        if order_id:
            self.populate_fields()
    
    def populate_fields(self):
        # Заполняем поля данными существующей заявки
        order_data = self.db.orders_db[self.order_id]
        self.client_entry.insert(0, order_data["client"])
        self.device_entry.insert(0, order_data["device"])
        self.problem_entry.insert(0, order_data["problem"])
        self.status_combobox.set(order_data["status"])
        self.price_entry.insert(0, order_data["cena"])
    
    def save_order(self):
        # Получаем данные из полей ввода
        client = self.client_entry.get().strip()
        device = self.device_entry.get().strip()
        problem = self.problem_entry.get().strip()
        status = self.status_combobox.get()
        price = self.price_entry.get().strip()
        
        # Проверяем обязательные поля
        if not client or not device:
            messagebox.showwarning("Ошибка", "ФИО и устройство должны быть заполнены!")
            return
        
        # Проверяем корректность цены
        try:
            price = float(price)
        except ValueError:
            messagebox.showwarning("Ошибка", "Цена должна быть числом!")
            return
        
        # Сохраняем данные
        if self.order_id:
            # Обновляем существующую заявку
            self.db.update_order(self.order_id, {"client": client, "device": device, "problem": problem, "status": status, "cena": price})
            messagebox.showinfo("Успех", f"Заявка {self.order_id} успешно обновлена!")
        else:
            # Создаем новую заявку
            max_id = max(map(int, self.db.orders_db.keys()), default=0)
            new_id = str(max_id + 1)
            self.db.add_order(new_id, client, device, problem, price)
            messagebox.showinfo("Успех", f"Новая заявка {new_id} успешно создана!")
        
        self.destroy()
        self.master.refresh_orders_list()  # Обновляем список заявок в главном окне


# Основное окно приложения
class MainApplication(Tk):
    def __init__(self):
        super().__init__()
        self.title("Сервисный центр")
        self.geometry("600x450")
        self.configure(bg="#2B3856")  # Темно-синий фон
        
        self.db = OrdersDatabase()
        
        self.create_menu()
        self.create_orders_list()
    
    def create_menu(self):
        # Панель меню
        menu_frame = Frame(self, bg="#2B3856")
        menu_frame.pack(pady=10)
        
        # Уменьшенные кнопки с фиксированными размерами
        Button(menu_frame, text="Создать", command=self.open_create_order_window, font=("Arial", 10), width=10, bg="#4CAF50", fg="white").pack(side=LEFT, padx=5)
        Button(menu_frame, text="Изменить", command=self.edit_order, font=("Arial", 10), width=10, bg="#FFC107", fg="black").pack(side=LEFT, padx=5)
        Button(menu_frame, text="Удалить", command=self.delete_order, font=("Arial", 10), width=10, bg="#F44336", fg="white").pack(side=LEFT, padx=5)
        Button(menu_frame, text="Экспорт", command=self.export_to_xml, font=("Arial", 10), width=10, bg="#2196F3", fg="white").pack(side=LEFT, padx=5)
        Button(menu_frame, text="Выход", command=self.quit_application, font=("Arial", 10), width=10, bg="#607D8B", fg="white").pack(side=LEFT, padx=5)
    
    def create_orders_list(self):
        # Таблица с заявками
        self.orders_text = Text(self, height=15, width=60, font=("Arial", 7))  # Уменьшенный шрифт
        self.orders_text.pack(padx=10, pady=10)
        self.orders_text.tag_configure("header", justify="center")
        self.orders_text.tag_configure("separator", justify="center")
        self.refresh_orders_list()
    
    def refresh_orders_list(self):
        # Обновление таблицы заявок
        self.orders_text.config(state=NORMAL)
        self.orders_text.delete(1.0, END)
        
        orders = self.db.get_all_orders()
        if not orders:
            self.orders_text.insert(END, "Нет ни одной заявки\n", "header")
        else:
            # Формируем таблицу с дополнительными колонками
            header = "{:<1} | {:<2} | {:<2} | {:<1} | {:<2} | {:<1}".format("ID", "ФИО Клиента", "Проблема | Устройство", "Статус", "Дата/Время",  "Цена")
            separator = "_" * 69
            
            self.orders_text.insert(END, header + "\n", "header")
            self.orders_text.insert(END, separator + "\n", "separator")
            
            for order_id, order in sorted(orders.items(), key=lambda x: int(x[0])):
                row = "{:<1} |{:<2} | {:<2} | {:<1} | {:<2} | {:<1}".format(order_id, order["client"],  order["problem"], order["device"], order["status"], order["create_datetime"], order["cena"])
                self.orders_text.insert(END, row + "\n")
        
        self.orders_text.config(state=DISABLED)
    
    def open_create_order_window(self):
        # Открытие окна создания новой заявки
        EditOrderWindow(self, self.db)
    
    def edit_order(self):
        # Ввод ID для редактирования заявки
        order_id = simpledialog.askstring("Редактирование заявки", "Введите ID заявки для редактирования:")
        if not order_id:
            return
        
        try:
            order_id = str(int(order_id))  # Приводим к строке для совместимости с ключами словаря
        except ValueError:
            messagebox.showwarning("Ошибка", "ID должен быть числом!")
            return
        
        if order_id not in self.db.orders_db:
            messagebox.showwarning("Ошибка", "Заявка с таким ID не найдена!")
            return
        
        EditOrderWindow(self, self.db, order_id)
    
    def delete_order(self):
        # Ввод ID для удаления заявки
        order_id = simpledialog.askstring("Удаление заявки", "Введите ID заявки для удаления:")
        if not order_id:
            return
        
        try:
            order_id = str(int(order_id))  # Приводим к строке для совместимости с ключами словаря
        except ValueError:
            messagebox.showwarning("Ошибка", "ID должен быть числом!")
            return
        
        if order_id not in self.db.orders_db:
            messagebox.showwarning("Ошибка", "Заявка с таким ID не найдена!")
            return
        
        confirm = messagebox.askyesno("Подтверждение", f"Удалить заявку {order_id}?")
        if confirm:
            self.db.delete_order(order_id)
            self.refresh_orders_list()
            messagebox.showinfo("Успех", f"Заявка {order_id} успешно удалена!")
    
    def export_to_xml(self):
        # Экспорт данных в XML
        self.db.export_to_xml()
    
    def quit_application(self):
        # Выход из приложения
        if messagebox.askokcancel("Выход", "Вы действительно хотите выйти?"):
            self.destroy()


if __name__ == "__main__":
    app = MainApplication()
    app.mainloop()
