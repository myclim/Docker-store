from django.db import transaction
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.views import View
from django.views.generic import ListView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils import timezone
import uuid

from product.models import Product
from order.models import Order, OrderItem
from order.forms import OrderCreateForm
from cart.utils import Cart


class OrderCreateView(LoginRequiredMixin, View):
    def get(self, request):
        cart = Cart(request)

        if cart.is_empty():
            messages.warning(request, "Ваша корзина пуста")
            return redirect("cart:cart_detail")

        form = OrderCreateForm(initial={"email": request.user.email})
        return render(
            request,
            "order/create.html",
            {
                "form": form,
                "cart": cart,
            },
        )

    def post(self, request):
        cart = Cart(request)
        if cart.is_empty():
            messages.warning(request, "Ваша корзина пуста")
            return redirect("cart:detail")

        form = OrderCreateForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    order = form.save(commit=False)
                    order.user = request.user
                    order.total_amount = cart.total_price()
                    order.order_number = str(uuid.uuid4())[:8].upper()
                    order.save()


                    order_items = []
                    for item in cart.get_items():
                        product = get_object_or_404(Product, pk=int(item["product_pk"]), is_active=True)
                        order_items.append(
                            OrderItem(
                                order=order,
                                product=product,
                                price=item["product_price"],
                                quantity=item["quantity"],
                            )
                        )
                        product.quantity -= item['quantity']
                        product.save()
                        
                    OrderItem.objects.bulk_create(order_items)
                    cart.clear()
                    messages.success(request, "Заказ успешно создан!")
                    return redirect('main')

            except Exception as e:
                messages.error(request, f"Ошибка при создании заказа: {str(e)}")
                return redirect("order:order_create")

        return render(
            request,
            "order/create.html",
            {
                "form": form,
                "cart": cart,
            },
        )


class OrderListView(LoginRequiredMixin, ListView):
    model = Order
    template_name = "order/list.html"
    context_object_name = "orders"
    paginate_by = 9

    def get_queryset(self):
        return (
            Order.objects.filter(user=self.request.user)
            .select_related("user")
            .prefetch_related("items")
        )
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = 'Order - page'
        context['current_status'] = self.request.GET.get('status', '')
        context['current_days'] = self.request.GET.get('days', '') 
        return context
    


class OrderDetailView(LoginRequiredMixin, DetailView):
    model = Order
    template_name = "order/detail.html"
    context_object_name = "order"

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related(
            "items__product"
        )



class OrderCancelView(LoginRequiredMixin, View):
    def post(self, request, order_pk):
        try:
            order = get_object_or_404(
                Order, 
                pk=order_pk,
                user=request.user
            )
            
            allowed_statuses = [Order.Status.PENDING, Order.Status.PROCESSING]
            if order.status not in allowed_statuses:
                messages.error(
                    request, 
                    f'Невозможно отменить заказ со статусом "{order.get_status_display()}". '
                    f'Отмена возможна только для заказов "В ожидании" или "В обработке".'
                )
                return redirect('order:order_detail', pk=order.pk)
            
            self._restore_stock(order)
            order.status = Order.Status.CANCELLED
            order.updated_at = timezone.now()
            order.save()
                        
            return redirect('order:order_detail', pk=order.pk)
            
        except Exception as e:
            messages.error(request, f'Ошибка при отмене заказа: {str(e)}')
            return redirect('order:order_list')

    
    def _restore_stock(self, order):
        for item in order.items.all():
            product = item.product
            product.quantity += item.quantity
            if product.quantity > 0:
                product.is_active = True
            product.save()
    