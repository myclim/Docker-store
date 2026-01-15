from cart.cart import DBCartBackend, SessionCartBackend


class Cart:
    
    def __init__(self, request):
        self.request = request
        
        if request.user.is_authenticated:
            self.backend = DBCartBackend(request.user)
            self._sync_with_session()
        else:
            self.backend = SessionCartBackend(request.session)
    
    def _sync_with_session(self):
        session_cart = self.request.session.get("cart", {})
        if not session_cart:
            return
        
        for cart_key, item in session_cart.items():
            self.backend.add(
                item["product_pk"],
                item["quantity"],
                update_quantity=False
            )
        
        del self.request.session["cart"]
        self.request.session.modified = True
    

    def add(self, *args, **kwargs):
        return self.backend.add(*args, **kwargs)
    
    def remove(self, *args, **kwargs):
        return self.backend.remove(*args, **kwargs)
    
    def clear(self):
        return self.backend.clear()
    
    def get_items(self):
        return self.backend.get_items()
    
    def total_price(self):
        return self.backend.total_price()
    
    def count(self):
        items = self.get_items()
        return sum(int(item['quantity']) for item in items)
    
    def __len__(self):
        return len(self.get_items())
    
    def is_empty(self):
        return len(self.get_items()) == 0