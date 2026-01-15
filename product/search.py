from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.core.exceptions import ValidationError
from product.models import Product


def search_products(search_term):

    if not search_term or not isinstance(search_term, str):
        raise ValidationError("Поисковый запрос не может быть пустым")

    search_term = search_term.strip()

    if search_term.isdigit():
        try:
            return get_object_or_404(Product, pk=int(search_term))
        except (ValueError, Product.DoesNotExist):
            pass

    if len(search_term) < 3:
        raise ValidationError("Минимальная длина 3 символа")

    queryset = Product.objects.filter(is_active=True)

    words = search_term.split()

    q_objects = Q()
    for word in words:
        if len(word) >= 3:
            word_q = Q(name__icontains=word) | Q(description__icontains=word)
            q_objects &= word_q

    if not q_objects.children:
        return queryset.none()

    results = queryset.filter(q_objects).distinct()
    results = results.select_related("category").prefetch_related("images")
    return results
