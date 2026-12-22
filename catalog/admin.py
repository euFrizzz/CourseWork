from django.contrib import admin
from import_export import fields, resources
from import_export.admin import ExportMixin
from simple_history.admin import SimpleHistoryAdmin

from .models import Accessory, Category, Product, Selection


class ProductResource(resources.ModelResource):
    id = fields.Field(attribute="id", column_name="ID устройства")
    category_name = fields.Field(column_name="Название категории")
    storage_display = fields.Field(column_name="Объём памяти")

    class Meta:
        model = Product
        fields = ("id", "category_name", "storage_display")
        export_order = ("id", "category_name", "storage_display")

    #1 - отбор строк для выгрузки
    def get_export_queryset(self, request):
        queryset = super().get_export_queryset(request)
        return queryset.filter(archived=False)

    #2 - форматиирование названия категории
    def dehydrate_category_name(self, product):
        return product.category.name

    #3 - форматирование объема памяти
    def dehydrate_storage_display(self, product):
        if product.storage_gb >= 1024:
            return f"{product.storage_gb // 1024} ТБ ({product.storage_gb} ГБ)"
        return f"{product.storage_gb} ГБ"

#настройка 5 - редактирование устройств прямо внутри карточки категории
class ProductInline(admin.TabularInline):
    model = Product
    extra = 0
    fields = ("name", "storage_gb", "price", "refurbished", "archived")

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "products_count")
    search_fields = ("name",)
    inlines = [ProductInline]

    @admin.display(description="Количество устройств")
    def products_count(self, obj):
        return obj.products.count()


@admin.register(Product)
class ProductAdmin(ExportMixin, SimpleHistoryAdmin):
    resource_class = ProductResource
    history_list_display = ["price", "storage_gb"]

    #Настройка 1: list_display + вычисляемая колонка через @admin.display
    list_display = (
        "id",
        "name",
        "category",
        "storage_gb",
        "price",
        "refurbished",
        "archived",
    )
    list_filter = ("category", "refurbished", "archived")

    #Настройка 2: search_fields - быстрый поиск по названию устройства
    search_fields = ("name",)

    #Настройка 3: list_filter - фильтрация каталога по категории и статусам
    list_filter = ("category", "refurbished", "archived")

    #Настройка 4: fieldsets — логическая группировка полей в форме редактирования
    fieldsets = (
        ("Основная информация", {"fields": ("name", "category", "storage_gb")}),
        ("Цена и статус", {"fields": ("price", "refurbished", "archived")}),
    )


@admin.register(Accessory)
class AccessoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name")
    search_fields = ("name",)
    filter_horizontal = ("products",)


@admin.register(Selection)
class SelectionAdmin(admin.ModelAdmin):
    list_display = ("id", "owner", "product", "accessory")
    list_filter = ("owner",)
    search_fields = ("owner__username", "product__name", "accessory__name")
