from shop.models import Variant

CART_SESSION_ID = 'cart'



class Cart:
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get(CART_SESSION_ID)
        if not cart:
            cart = self.session[CART_SESSION_ID] = {}
        self.cart = cart


    def add(self, variant, quantity):
        variant_id = str(variant.id)
        if variant_id not in self.cart:
            self.cart[variant_id] = {
                'quantity': 0,
                'price': str(variant.total_price),
                'weight': int(variant.product.weight),
            }
        if self.cart[variant_id]['quantity'] < variant.amount:
            self.cart[variant_id]['quantity'] += quantity
            self.save()

    def increase_quantity_by_one(self, variant):
        variant_id = str(variant.id)
        if self.cart[variant_id]['quantity'] < variant.amount:
            self.cart[variant_id]['quantity'] += 1
            self.save()

    def decrease_quantity_by_one(self, variant):
        variant_id = str(variant.id)
        self.cart[variant_id]['quantity'] -= 1
        self.save()

        if self.cart[variant_id]['quantity'] == 0:
            self.remove_all(variant)

    def remove(self, variant, quantity):
        variant_id = str(variant.id)
        if variant_id not in self.cart:
            self.cart[variant_id] = {'quantity': 1, 'price': str(variant.total_price)}
        self.cart[variant_id]['quantity'] -= quantity
        self.save()

    def remove_all(self, variant):
        variant_id = str(variant.id)
        del self.cart[variant_id]
        self.save()

    def get_total_price(self):
        return int(sum(int(item['price']) * item['quantity'] for item in self.cart.values()))

    def get_total_price_with_weight_and_coupon(self):
        coupon = self.session.get('coupon_discount')
        if coupon is not None:
            return self.get_total_price() + self.get_total_weight_price() - coupon
        else:
            return self.get_total_price() + self.get_total_weight_price()


    def get_total_weight(self):
        return int(sum(int(item['weight']) * item['quantity'] for item in self.cart.values()))

    def get_total_weight_price(self):
        from order.views import calculate_shipping_price
        total_weight = int(sum(int(item['weight']) * item['quantity'] for item in self.cart.values()))
        shipping_price = calculate_shipping_price(total_weight)
        return shipping_price

    def get_item_count(self):
        return sum(item['quantity'] for item in self.cart.values())



    def calculate_tax(self):
        total = self.get_total_price() * (5 / 100)
        return int(total)

    def clear(self):
        self.session[CART_SESSION_ID] = {}
        self.save()

    def __len__(self):
        return sum(item['quantity'] for item in self.cart.values())

    def __iter__(self):
        variants_ids = self.cart.keys()
        variants = Variant.objects.filter(id__in=variants_ids)
        for variant in variants:
            self.cart[str(variant.id)]['variant'] = variant

        for data in self.cart.values():
            yield data

    def save(self):
        self.session.modified = True
