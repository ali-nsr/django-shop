from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin

from .manager import UserManager


class User(AbstractBaseUser, PermissionsMixin):
    first_name = models.CharField(max_length=250, null=True, blank=True, verbose_name='نام')
    last_name = models.CharField(max_length=250, null=True, blank=True, verbose_name='نام خانوادگی')
    email = models.EmailField(max_length=250, unique=True, null=True, blank=True, verbose_name='ایمیل')
    phone = models.CharField(max_length=11, unique=True, verbose_name='شماره تلفن')
    is_superuser = models.BooleanField(default=False, verbose_name='مدیر')
    is_active = models.BooleanField(default=True, verbose_name='فعال / غیر فعال')
    is_admin = models.BooleanField(default=False, verbose_name='ادمین')
    is_verified = models.BooleanField(default=False, verbose_name='تایید شده / نشده')
    temp_code = models.CharField(max_length=255, null=True, blank=True, verbose_name='کد موقت')
    created_date = models.DateTimeField(auto_now_add=True, verbose_name='تاریخ عضویت')
    updated_date = models.DateTimeField(auto_now=True, verbose_name='تاریخ بروزرسانی')

    objects = UserManager()

    USERNAME_FIELD = 'phone'
    REQUIRED_FIELDS = []

    class Meta:
        verbose_name = 'کاربر'
        verbose_name_plural = 'کاربر ها'

    def __str__(self):
        if self.first_name and self.last_name:
            return f'{self.first_name} {self.last_name}'
        else:
            return self.phone

    def is_staff(self):
        return self.is_superuser

    def full_name(self):
        if self.first_name and self.last_name:
            return f'{self.first_name} {self.last_name}'
        else:
            return self.phone
