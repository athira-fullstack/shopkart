from django.contrib import admin
from .models import Category, Product

# Register your models here.

# admin.register(Category)


class CategoryAdmin(admin.ModelAdmin):
    # Fields shown in admin list
    list_display = ('id', 'name', 'status', 'created_at')
    search_fields = ('name',)  # Search by name
    list_filter = ('status', 'created_at')  # Filter by these fields
    ordering = ('-created_at',)  # Show newest first


# admin.register(Product)


class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'name', 'category', 'vendor',
        'quantity', 'selling_price', 'status',
        'trending', 'created_at'
    )
    search_fields = ('name', 'vendor',)  # Search by product name or vendor
    list_filter = ('status', 'trending', 'category',
                   'created_at')  # Add filter options
    ordering = ('-created_at',)
    list_per_page = 20   # 👈 show 20 products per page


admin.site.register(Category, CategoryAdmin)
admin.site.register(Product, ProductAdmin)
