from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import View, ListView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages


from product.forms import ProductForm, ProductImageForm, ProductImageFormSet, SearchForm
from product.models import Category, Product, ProductImage
from product.search import search_products


class MainView(ListView):
    model = Product
    context_object_name = "products"
    paginate_by = 9
    template_name = "product/main.html"

    def get_queryset(self):
        products = Product.objects.filter(is_active=True)

        on_sale = self.request.GET.get("on_sale")
        order_by = self.request.GET.get("order_by")
        category = self.request.GET.get("category")
        q = self.request.GET.get("q")

        if q:
            products = search_products(q)

        if category:
            products = products.filter(category__slug=category)

        if on_sale:
            products = products.filter(discount__gt=0)

        if order_by:
            products = products.order_by(order_by)

        return products

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Product list"

        query_params = self.request.GET.copy()
        if "page" in query_params:
            del query_params["page"]
        context["query_params"] = query_params.urlencode()
        return context


class ProductDetailView(View):
    def get(self, request, slug):
        product = Product.objects.select_related('category', 'user')\
                                     .prefetch_related('images')\
                                     .get(slug=slug, is_active=True)

        context = {"product": product, "title": f"Page - {product.name}"}
        return render(request, "product/detail.html", context=context)


class ProductCreateView(LoginRequiredMixin, View):
    def get(self, request):
        product_form = ProductForm()
        context = {
            "title": "Создание товара",
            "form": product_form,
            "categories": Category.objects.all(),
        }
        return render(request, "product/create.html", context)

    def post(self, request):
        product_form = ProductForm(request.POST)

        if product_form.is_valid():
            try:
                product = product_form.save(commit=False)
                product.user = request.user
                product.save()
                main_image_index = request.POST.get("main_image")

                for i in range(1, 6):
                    image_field_name = f"image_{i}"
                    image = request.FILES.get(image_field_name)

                    if image:
                        is_main = str(i) == main_image_index

                        ProductImage.objects.create(
                            product=product,
                            image=image,
                            is_main=is_main
                        )

                messages.success(request, "Товар успешно создан!")
                return redirect("product:detail", slug=product.slug)

            except Exception as e:
                messages.error(request, f"Ошибка при сохранении: {str(e)}")
                if 'product' in locals():
                    product.delete()
        else:
            messages.error(request, "Исправьте ошибки в форме")

        context = {
            "title": "Создание товара",
            "form": product_form,
            "categories": Category.objects.all(),
        }
        return render(request, "product/create.html", context)
    

class ProductUpdateView(LoginRequiredMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = "product/update.html"

    def get_success_url(self):
        return reverse_lazy("product:detail", kwargs={"slug": self.object.slug})

    def get_queryset(self):
        """Ограничиваем queryset товарами текущего пользователя"""
        return Product.objects.filter(user=self.request.user)

    def get_context_data(self, **kwargs):
        """Добавляем формсет и категории в контекст"""
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context["formset"] = ProductImageFormSet(
                self.request.POST, self.request.FILES, instance=self.object
            )
        else:
            context["formset"] = ProductImageFormSet(instance=self.object)
        
        # Добавляем категории для отображения в селекте
        context["categories"] = Category.objects.all()
        return context

    def form_valid(self, form):
        """Обработка валидных данных формы и формсета"""
        context = self.get_context_data()
        formset = context["formset"]

        if formset.is_valid():
            with transaction.atomic():
                # Сохраняем продукт
                self.object = form.save(commit=False)
                self.object.user = self.request.user
                self.object.save()
                
                # Сохраняем формсет
                instances = formset.save(commit=False)
                
                # Проверяем, что только одно изображение помечено как главное
                main_images = [img for img in instances if img.is_main]
                if len(main_images) > 1:
                    # Оставляем только первое как главное
                    for i, img in enumerate(main_images):
                        if i > 0:
                            img.is_main = False
                
                # Сохраняем все изображения
                for instance in instances:
                    instance.product = self.object
                    instance.save()
                
                # Удаляем отмеченные изображения
                for obj in formset.deleted_objects:
                    obj.delete()

            messages.success(self.request, "Товар успешно обновлен!")
            return redirect(self.get_success_url())
        else:
            return self.render_to_response(self.get_context_data(form=form))

    def form_invalid(self, form):
        messages.error(self.request, "Пожалуйста, исправьте ошибки в форме.")
        return super().form_invalid(form)

# class ProductUpdateView(LoginRequiredMixin, UpdateView):
#     model = Product
#     form_class = ProductForm
#     template_name = "product/update.html"

#     def get_success_url(self):
#         return reverse_lazy("product:detail", kwargs={"slug": self.object.slug})

#     def get_queryset(self):
#         """Ограничиваем queryset товарами текущего пользователя"""
#         return Product.objects.filter(user=self.request.user)

#     def get_context_data(self, **kwargs):
#         """Добавляем формсет в контекст"""
#         context = super().get_context_data(**kwargs)
#         if self.request.POST:
#             context["formset"] = ProductImageFormSet(
#                 self.request.POST, self.request.FILES, instance=self.object
#             )
#         else:
#             context["formset"] = ProductImageFormSet(instance=self.object)
#         return context

#     def form_valid(self, form):
#         """Обработка валидных данных формы и формсета"""
#         context = self.get_context_data()
#         formset = context["formset"]

#         if formset.is_valid():
#             with transaction.atomic():
#                 self.object = form.save()
#                 formset.instance = self.object
#                 formset.save()

#             messages.success(self.request, "Товар успешно обновлен!")
#             return redirect(self.get_success_url())
#         else:
#             return self.render_to_response(self.get_context_data(form=form))

#     def form_invalid(self, form):
#         messages.error(self.request, "Пожалуйста, исправьте ошибки в форме.")
#         return super().form_invalid(form)


class ProductDeleteView(LoginRequiredMixin, View):
    def delete_product(self, slug):
        user = self.request.user
        product = get_object_or_404(Product, slug=slug, user=user)
        if product:
            messages.success(self.request, f'"{product.name}" - DELETE')
            product.delete()

        else:
            messages.success(self.request, f"We cant find product")

    def get(self, request, slug):
        self.delete_product(slug=slug)
        return redirect(request.META.get("HTTP_REFERER", "main"))

    def post(self, request, slug):
        self.delete_product(slug=slug)
        return redirect("main")
