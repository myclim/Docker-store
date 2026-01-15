// static/js/messages.js - минимальная рабочая версия
document.addEventListener('DOMContentLoaded', function() {
    console.log('✅ Messages.js loaded');
    
    // 1. Создаем контейнер для фиксированных сообщений
    let container = document.getElementById('fixed-messages-container');
    if (!container) {
        container = document.createElement('div');
        container.id = 'fixed-messages-container';
        container.className = 'fixed-messages-container';
        document.body.appendChild(container);
        console.log('✅ Created messages container');
    }
    
    // 2. Функция для показа сообщения
    window.showMessage = function(text, type = 'info', duration = 5000) {
        console.log(`📨 Showing: ${text.substring(0, 50)}... (${type})`);
        
        // Создаем элемент
        const message = document.createElement('div');
        message.className = `fixed-message ${type}`;
        message.innerHTML = `
            <div class="message-content">
                <span class="message-text">${text}</span>
                <button class="message-close">&times;</button>
            </div>
            <div class="message-progress"></div>
        `;
        
        // Настраиваем прогресс-бар
        const progressBar = message.querySelector('.message-progress');
        if (progressBar) {
            progressBar.style.animationDuration = (duration / 1000) + 's';
        }
        
        // Добавляем в контейнер
        container.appendChild(message);
        
        // Кнопка закрытия
        const closeBtn = message.querySelector('.message-close');
        closeBtn.addEventListener('click', function() {
            message.remove();
        });
        
        // Автозакрытие
        setTimeout(() => message.remove(), duration);
        
        return message;
    };
    
    // 3. Обработка Django сообщений
    function processMessages() {
        console.log('🔍 Processing messages...');
        
        // Способ A: Читаем из data-атрибутов
        const dataContainer = document.getElementById('django-messages-data');
        if (dataContainer) {
            const messageElements = dataContainer.querySelectorAll('div[data-message]');
            
            messageElements.forEach(el => {
                const text = el.getAttribute('data-message');
                const type = el.getAttribute('data-type') || 'info';
                
                showMessage(text, type, 5000);
                el.remove();
            });
            
            // Удаляем пустой контейнер
            if (dataContainer.children.length === 0) {
                dataContainer.remove();
            }
        }
        
        // Способ B: Ищем стандартные алерты (на всякий случай)
        const alerts = document.querySelectorAll('.alert:not(.fixed-message)');
        alerts.forEach(alert => {
            const text = alert.textContent.replace('×', '').trim();
            if (!text) return;
            
            let type = 'info';
            if (alert.classList.contains('alert-success')) type = 'success';
            else if (alert.classList.contains('alert-danger')) type = 'error';
            else if (alert.classList.contains('alert-warning')) type = 'warning';
            else if (alert.classList.contains('alert-info')) type = 'info';
            
            showMessage(text, type, 5000);
            alert.style.display = 'none';
        });
    }
    
    // 4. Запускаем обработку
    setTimeout(processMessages, 100);
    
    // 5. Для тестирования из консоли
    console.log('💡 Test with: showMessage("Test message!", "success", 3000)');
});