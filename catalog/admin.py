from django.contrib import admin
from .models import Accessory, Category, Product, Selection

admin.site.register(Category)
admin.site.register(Product)
admin.site.register(Accessory)
admin.site.register(Selection)
