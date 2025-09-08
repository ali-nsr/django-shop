from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group
from .models import *
from .forms import UserCreateForm, UserChangeForm


class UserAdmin(BaseUserAdmin):
    form = UserChangeForm
    add_form = UserCreateForm
    list_display = (
        'phone', 'is_superuser', 'is_admin', 'is_verified', 'is_active', 'created_date',)
    list_filter = ('phone', 'is_active')
    fieldsets = (
        ('اطلاعات', {'fields': ('phone', 'email', 'first_name', 'last_name', 'temp_code', 'password',)}),
        ('دسترسی ها', {'fields': ('is_active', 'is_verified', 'is_superuser', 'is_admin', 'groups',)}),
        ('تاریخ ها', {'fields': ('last_login',)}),
    )

    add_fieldsets = (
        (
            None,
            {'fields': ('phone', 'password1', 'password2', 'is_active', 'is_verified', 'is_superuser',)}),
    )
    search_fields = ('phone',)
    ordering = ('-created_date',)
    readonly_fields = ('temp_code', 'password')
    filter_horizontal = ('groups',)


admin.site.register(User, UserAdmin)
