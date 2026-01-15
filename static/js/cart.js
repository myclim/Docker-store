// static/js/cart.js
class CartModal {
    constructor() {
        this.modalElement = document.getElementById('cartModal');
        this.modal = this.modalElement ? new bootstrap.Modal(this.modalElement) : null;
        this.cartCount = document.querySelector('.cart-count');
        this.init();
    }

    init() {
        this.bindEvents();
        this.updateCartCount();
        this.bindGlobalEvents();
    }

    bindEvents() {
        // Открытие корзины через Bootstrap Modal
        document.querySelectorAll('.open-cart').forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.preventDefault();
                this.open();
            });
        });

        // Обновление содержимого при открытии модального окна
        if (this.modalElement) {
            this.modalElement.addEventListener('show.bs.modal', () => {
                this.loadCartContent();
            });
        }

        // Делегирование событий внутри модального окна
        if (this.modalElement) {
            this.modalElement.addEventListener('click', (e) => {
                const target = e.target;
                
                // Удаление товара
                if (target.closest('.remove-item')) {
                    const productId = target.closest('.remove-item').dataset.productId;
                    this.removeItem(productId);
                    e.preventDefault();
                }
                
                // Изменение количества
                if (target.closest('.update-quantity')) {
                    const btn = target.closest('.update-quantity');
                    const productId = btn.dataset.productId;
                    const action = btn.dataset.action;
                    this.updateQuantity(productId, action);
                    e.preventDefault();
                }
                
                // Очистка корзины
                if (target.closest('#clear-cart-modal')) {
                    this.clearCart();
                    e.preventDefault();
                }
            });
        }
    }

    open() {
        if (this.modal) {
            this.modal.show();
        }
    }

    close() {
        if (this.modal) {
            this.modal.hide();
        }
    }

    loadCartContent() {
        fetch('/cart/modal-content/')
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    const content = document.getElementById('cart-modal-content');
                    if (content) {
                        content.innerHTML = data.html;
                    }
                    this.updateCartCount(data.total_quantity);
                }
            })
            .catch(error => {
                console.error('Error loading cart content:', error);
                this.showMessage('Ошибка загрузки корзины', 'error');
            });
    }
    
    // Глобальные обработчики для кнопок добавления в корзину
    bindGlobalEvents() {
        // Делегирование событий на весь документ
        document.addEventListener('click', (e) => {
            // Кнопки добавления в корзину (атрибут data-add-to-cart)
            const addToCartBtn = e.target.closest('[data-add-to-cart]');
            if (addToCartBtn) {
                e.preventDefault();
                const productId = addToCartBtn.dataset.addToCart;
                const quantity = parseInt(addToCartBtn.dataset.quantity || '1');
                this.addToCart(productId, quantity, addToCartBtn);
            }
            
            // Кнопки удаления товара вне модального окна
            const removeBtn = e.target.closest('[data-remove-from-cart]');
            if (removeBtn) {
                e.preventDefault();
                const productId = removeBtn.dataset.removeFromCart;
                this.removeItem(productId);
            }
        });
    }

    // Добавление товара в корзину
    addToCart(productId, quantity = 1, button = null) {
        // Показываем индикатор загрузки
        if (button) {
            const originalText = button.innerHTML;
            button.innerHTML = '<span class="spinner-border spinner-border-sm"></span>';
            button.disabled = true;
        }

        fetch(`/cart/add/${productId}/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
                'X-CSRFToken': this.getCookie('csrftoken')
            },
            body: `quantity=${quantity}`
        })
        .then(response => response.json())
        .then(data => {
            // Восстанавливаем кнопку
            if (button) {
                setTimeout(() => {
                    button.innerHTML = originalText || 'В корзину';
                    button.disabled = false;
                }, 500);
            }

            if (data.success) {
                // Показываем сообщение
                if (window.showMessage && typeof window.showMessage === 'function') {
                    window.showMessage(data.message || 'Товар добавлен в корзину', 'success', 3000);
                }
                
                // Обновляем счетчик
                this.updateCartCount(data.total_quantity || data.cart_count);
                
                // Обновляем содержимое модального окна, если оно открыто
                if (this.modalElement && this.modalElement.classList.contains('show')) {
                    this.loadCartContent();
                }
            } else {
                // Показываем ошибку
                if (window.showMessage && typeof window.showMessage === 'function') {
                    window.showMessage(data.error || 'Ошибка добавления товара', 'error', 3000);
                }
            }
        })
        .catch(error => {
            console.error('Error adding to cart:', error);
            if (window.showMessage && typeof window.showMessage === 'function') {
                window.showMessage('Ошибка соединения', 'error', 3000);
            }
            
            // Восстанавливаем кнопку
            if (button) {
                button.innerHTML = originalText || 'В корзину';
                button.disabled = false;
            }
        });
    }

    updateQuantity(productId, action) {
        const quantityElement = document.querySelector(`[data-product-id="${productId}"] .quantity-value`);
        if (!quantityElement) return;
        
        let quantity = parseInt(quantityElement.textContent);
        
        if (action === 'increase') {
            quantity++;
        } else if (action === 'decrease' && quantity > 1) {
            quantity--;
        } else {
            return;
        }

        fetch(`/cart/update/${productId}/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
                'X-CSRFToken': this.getCookie('csrftoken')
            },
            body: `quantity=${quantity}`
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                // Показываем сообщение об успешном обновлении
                // if (window.showMessage && typeof window.showMessage === 'function') {
                //     window.showMessage('Количество обновлено', 'success', 2000);
                // }
                
                this.loadCartContent();
                this.updateCartCount(data.total_quantity);
            } else {
                if (window.showMessage && typeof window.showMessage === 'function') {
                    window.showMessage(data.error || 'Ошибка обновления', 'error', 3000);
                }
            }
        })
        .catch(error => {
            console.error('Error updating quantity:', error);
            if (window.showMessage && typeof window.showMessage === 'function') {
                window.showMessage('Ошибка соединения', 'error', 3000);
            }
        });
    }

    removeItem(productId) {
        if (confirm('Удалить товар из корзины?')) {
            fetch(`/cart/remove/${productId}/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'X-CSRFToken': this.getCookie('csrftoken')
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // Показываем сообщение об удалении
                    if (window.showMessage && typeof window.showMessage === 'function') {
                        window.showMessage('Товар удален из корзины', 'info', 3000);
                    }
                    
                    this.loadCartContent();
                    this.updateCartCount(data.total_quantity);
                    
                    // Если мы на странице корзины, перезагружаем страницу
                    if (window.location.pathname.includes('/cart/')) {
                        setTimeout(() => window.location.reload(), 1000);
                    }
                } else {
                    if (window.showMessage && typeof window.showMessage === 'function') {
                        window.showMessage('Ошибка удаления товара', 'error', 3000);
                    }
                }
            })
            .catch(error => {
                console.error('Error removing item:', error);
                if (window.showMessage && typeof window.showMessage === 'function') {
                    window.showMessage('Ошибка соединения', 'error', 3000);
                }
            });
        }
    }

    // Метод для очистки корзины
    clearCart() {
        if (confirm('Очистить всю корзину?')) {
            fetch('/cart/clear/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'X-CSRFToken': this.getCookie('csrftoken')
                }
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    if (window.showMessage && typeof window.showMessage === 'function') {
                        window.showMessage('Корзина очищена', 'info', 3000);
                    }
                    
                    this.loadCartContent();
                    this.updateCartCount(0);
                    
                    // Закрываем модальное окно
                    this.close();
                    
                    // Если мы на странице корзины, перезагружаем страницу
                    if (window.location.pathname.includes('/cart/')) {
                        setTimeout(() => window.location.reload(), 1000);
                    }
                }
            })
            .catch(error => {
                console.error('Error clearing cart:', error);
                if (window.showMessage && typeof window.showMessage === 'function') {
                    window.showMessage('Ошибка очистки корзины', 'error', 3000);
                }
            });
        }
    }

    updateCartCount(count = null) {
        if (count !== null) {
            if (this.cartCount) {
                this.cartCount.textContent = count;
                this.cartCount.style.display = count > 0 ? 'flex' : 'none';
            }
        } else {
            fetch('/cart/modal-content/')
                .then(response => response.json())
                .then(data => {
                    if (data.success && this.cartCount) {
                        this.cartCount.textContent = data.total_quantity;
                        this.cartCount.style.display = data.total_quantity > 0 ? 'flex' : 'none';
                    }
                })
                .catch(error => {
                    console.error('Error updating cart count:', error);
                });
        }
    }

    // Метод для отображения сообщений (запасной вариант, если showMessage не загрузился)
    showMessage(text, type = 'info', duration = 3000) {
        // Используем встроенную функцию, если она есть
        if (window.showMessage && typeof window.showMessage === 'function') {
            window.showMessage(text, type, duration);
        } else {
            // Простой fallback alert
            console.log(`${type.toUpperCase()}: ${text}`);
            alert(text);
        }
    }

    getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }

    // Публичный метод для добавления товара (можно вызывать извне)
    static addProduct(productId, quantity = 1) {
        if (window.cartModal) {
            window.cartModal.addToCart(productId, quantity);
        }
    }

    // Публичный метод для открытия корзины
    static openCart() {
        if (window.cartModal) {
            window.cartModal.open();
        }
    }
}

// Инициализация при загрузке страницы
document.addEventListener('DOMContentLoaded', () => {
    window.cartModal = new CartModal();
    
    // Добавляем глобальные обработчики для страницы корзины
    if (window.location.pathname.includes('/cart/')) {
        // Обработчик для очистки корзины на странице корзины
        const clearCartBtn = document.querySelector('.clear-cart-btn');
        if (clearCartBtn) {
            clearCartBtn.addEventListener('click', (e) => {
                e.preventDefault();
                window.cartModal.clearCart();
            });
        }

        // Обработчики для изменения количества на странице корзины
        document.querySelectorAll('.update-quantity-btn').forEach(btn => {
            btn.addEventListener('click', function() {
                const productId = this.dataset.productId;
                const action = this.dataset.action;
                window.cartModal.updateQuantity(productId, action);
            });
        });

        // Обработчики для удаления товара на странице корзины
        document.querySelectorAll('.remove-item-btn').forEach(btn => {
            btn.addEventListener('click', function() {
                const productId = this.dataset.productId;
                window.cartModal.removeItem(productId);
            });
        });
    }
});

// Глобальные хелперы для использования в любом месте
window.CartHelper = {
    add: (productId, quantity = 1) => CartModal.addProduct(productId, quantity),
    open: () => CartModal.openCart(),
    remove: (productId) => {
        if (window.cartModal) {
            window.cartModal.removeItem(productId);
        }
    },
    update: (productId, quantity) => {
        // Реализация обновления через прямой fetch
        fetch(`/cart/update/${productId}/`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
                'X-CSRFToken': window.cartModal?.getCookie('csrftoken') || ''
            },
            body: `quantity=${quantity}`
        });
    }
};
