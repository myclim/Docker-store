document.addEventListener('DOMContentLoaded', function () {
    const sameAddressCheckbox = document.getElementById('sameAddress');
    const shippingAddress = document.getElementById('id_shipping_address');
    const billingAddress = document.getElementById('id_billing_address');

    if (sameAddressCheckbox && shippingAddress && billingAddress) {
        sameAddressCheckbox.addEventListener('change', function () {
            if (this.checked) {
                billingAddress.value = shippingAddress.value;
                billingAddress.readOnly = true;
                billingAddress.classList.add('bg-light');
            } else {
                billingAddress.readOnly = false;
                billingAddress.classList.remove('bg-light');
            }
        });
    }

    // Анимация отправки формы
    const orderForm = document.getElementById('orderForm');
    const submitBtn = document.getElementById('submitBtn');
    const submitText = document.querySelector('.submit-text');
    const spinner = submitBtn.querySelector('.spinner-border');

    if (orderForm) {
        orderForm.addEventListener('submit', function () {
            submitBtn.disabled = true;
            submitText.textContent = 'Оформляем заказ...';
            spinner.classList.remove('d-none');
        });
    }

    // Обработка выбора способа оплаты
    document.querySelectorAll('.payment-option-card input[type="radio"]').forEach(radio => {
        radio.addEventListener('change', function () {
            // Убираем класс selected со всех карточек
            document.querySelectorAll('.payment-option-card').forEach(card => {
                card.classList.remove('selected');
            });

            // Добавляем класс selected к родительской карточке выбранного radio
            if (this.checked) {
                this.closest('.payment-option-card').classList.add('selected');
            }
        });

        // Инициализация: выделяем выбранный по умолчанию
        if (radio.checked) {
            radio.closest('.payment-option-card').classList.add('selected');
        }
    });

    // Клик по карточке выбирает radio
    document.querySelectorAll('.payment-option-card').forEach(card => {
        card.addEventListener('click', function (e) {
            const radio = this.querySelector('input[type="radio"]');
            if (radio && !radio.disabled) {
                radio.checked = true;
                radio.dispatchEvent(new Event('change'));
            }
        });
    });

    // Валидация формы
    (function () {
        'use strict'

        var forms = document.querySelectorAll('.needs-validation')

        Array.prototype.slice.call(forms)
            .forEach(function (form) {
                form.addEventListener('submit', function (event) {
                    if (!form.checkValidity()) {
                        event.preventDefault()
                        event.stopPropagation()
                    }

                    form.classList.add('was-validated')
                }, false)
            })
    })()

    document.querySelectorAll('.order-items .d-flex').forEach(item => {
        item.addEventListener('mouseenter', function () {
            this.style.backgroundColor = '#f8f9fa';
            this.style.borderRadius = '8px';
            this.style.transition = 'background-color 0.3s';
        });

        item.addEventListener('mouseleave', function () {
            this.style.backgroundColor = '';
        });
    });
});