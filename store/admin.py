from urllib import request

from django.contrib import admin
from django.db.models import Count
from django.utils.html import format_html, urlencode
from django.urls import reverse
from . import models

# Register your models here.


#registering the model Product in admin site
@admin.register(models.Product)
class ProductAdmin(admin.ModelAdmin):
  list_display = ['title', 'unit_price', 'inventory_status', 'collection']
  list_editable = ['unit_price']
  ordering = ['title', 'unit_price']
  list_per_page = 10
  # to show inventory status in admin site by ordering
  @admin.display(ordering='inventory')
  def inventory_status(self, Product):
      if 1 <= Product.inventory < 10:
          return 'Low'
      elif Product.inventory == 0:
          return 'Out of Stock'
      return 'In Stock'

# registering the model Customer in admin site
@admin.register(models.Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['first_name', 'last_name', 'membership', 'orders']
    list_editable = ['membership']
    ordering = ['first_name', 'last_name']
    list_per_page = 10
    
    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            orders_count=Count('order')
        )
    # to annotate the orders count of each customer in admin site by ordering

    @admin.display(ordering='orders_count')
    def orders(self, customer):
        url = (
            reverse('admin:store_order_changelist')
            + '?'
            + urlencode({'customer__id': customer.id})
        )

        return format_html(
            '<a href="{}">{}</a>',
            url,
            customer.order_set.count()
        )


#registering the model Order in admin site
@admin.register(models.Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'placed_at', 'customer', 'payment_status', 'products']
    list_per_page = 10
    # to show products in admin site by ordering
    def products(self, products):
        return ", ".join(
            prod.product.title for prod in products.orderitem_set.all()
        )


#registering the model Collection in admin site
@admin.register(models.Collection)
class CollectionAdmin(admin.ModelAdmin):
    list_display = ['title', 'products_count']
    '''
        and also to make it clickable
        to show the products in that collection
    '''
    @admin.display(ordering='products_count')

    def products_count (self, collection):
        url = (
                reverse('admin:store_product_changelist')
                + '?' 
                + urlencode({
                    'collection__id' : str(collection.id)
                    }) 
                )
        return format_html('<a href="{}">{}</a>', url, collection.products_count)
    # to annotate the products count of each collection in admin site by ordering
    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            products_count = Count('product')
        )