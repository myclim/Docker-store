# Django E-commerce Project

Учебный / pet-проект на **Django**, реализующий базовый функционал интернет-магазина: товары, корзина, заказы и пользовательские аккаунты.

## 🚀 Стек технологий

- Python 3.x  
- Django  
- Class-Based Views (CBV)  
- SQLite / PostgreSQL (по желанию)  
- HTML / CSS / JavaScript  

---

## 📦 Основной функционал

### 👤 Пользователи
- Регистрация
- Авторизация / выход
- Профиль пользователя
- Обновление данных профиля

### 🛍️ Товары
- Просмотр детальной страницы товара
- Создание, обновление и удаление товаров
- Добавление товара в избранное

### 🛒 Корзина
- Добавление товара в корзину
- Обновление количества
- Удаление товара
- Очистка корзины
- Загрузка содержимого корзины в модальном окне

### 📑 Заказы
- Создание заказа
- Просмотр списка заказов
- Детальная информация о заказе
- Отмена заказа

---

## 🔗 URL-маршруты

### Cart (`/cart/`)
| URL | Описание |
|----|---------|
| `/` | Детали корзины |
| `add/<int:product_id>/` | Добавить товар |
| `update/<int:product_id>/` | Обновить количество |
| `remove/<int:product_id>/` | Удалить товар |
| `clear/` | Очистить корзину |
| `modal-content/` | Контент корзины для модального окна |

---

### Order (`/order/`)
| URL | Описание |
|----|---------|
| `create/` | Создание заказа |
| `list/` | Список заказов |
| `detail/<int:pk>/` | Детали заказа |
| `cancel/<int:order_pk>/` | Отмена заказа |

---

### Product (`/product/`)
| URL | Описание |
|----|---------|
| `detail/<slug:slug>/` | Детали товара |
| `create/` | Создание товара |
| `update/<slug:slug>/` | Обновление товара |
| `delete/<slug:slug>/` | Удаление товара |
| `favorite/<int:product_id>/` | Добавить в избранное |

---

### User (`/user/`)
| URL | Описание |
|----|---------|
| `profile/` | Профиль пользователя |
| `login/` | Вход |
| `register/` | Регистрация |
| `logout/` | Выход |
| `update/` | Обновление профиля |

---

## ⚙️ Установка и запуск

```bash
git clone https://github.com/your-username/your-repository.git
cd your-repository
python -m venv venv
source venv/bin/activate  # Linux / Mac
venv\Scripts\activate     # Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
