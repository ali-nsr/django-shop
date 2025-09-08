from django.views import View
from django.contrib.auth import login, logout, authenticate
from django.utils.crypto import get_random_string
from django.contrib import messages
from django.shortcuts import render, redirect
from random import randint

from .models import *
from .tasks import send_verification_phone_sms_async


class LoginView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('shop:index')
        return render(request, 'accounts/login.html')

    def post(self, request):
        phone = request.POST['phone']
        password = request.POST['password']
        if User.objects.filter(phone=phone).exists():
            if not authenticate(phone=phone, password=password):
                messages.warning(request, f'شماره موبایل یا رمز عبور اشتباه است')
                return redirect(request.META['HTTP_REFERER'])
            else:
                user = authenticate(request, username=phone, password=password)
                login(request, user)
                messages.success(request, f'خوش اومدی {user}')
                return redirect('shop:index')
        else:
            messages.warning(request, f'شماره موبایل یا رمز عبور اشتباه است')
            return redirect(request.META['HTTP_REFERER'])


class RegisterView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('/')
        return render(request, 'accounts/register.html')

    def post(self, request):
        phone = request.POST['phone']
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']
        user = User.objects.filter(phone=phone).exists()
        if user:
            messages.error(request, 'کاربر وارد شده از قبل موجود است')
            return redirect(request.META['HTTP_REFERER'])
        else:
            if password != confirm_password:
                messages.warning(request, 'رمز عبور با تکرار رمز عبور برابر نیست')
                return redirect(request.META['HTTP_REFERER'])
            else:
                new_user = User(phone=phone, password=password)
                new_user.set_password(password)
                new_user.is_active = True
                new_user.is_verified = True
                new_user.save()
                login(request, new_user)

                # sms to user
                verify_code = randint(1111, 9999)
                request.session['verify_phone'] = verify_code
                send_verification_phone_sms_async(verify_code, phone)

                messages.success(request, 'خیلییی خوش اومدی 🤩 شماره موبایلت رو تایید کن و تمام')
                return redirect('accounts:verify-phone')


class VerifyPhone(View):
    def get(self, request):
        if request.user.is_authenticated and request.user.is_verified:
            return redirect('/')
        return render(request, 'accounts/verify_phone.html')

    def post(self, request):
        user = request.user

        verify_code = request.POST['verify_code']
        if int(verify_code) == int(request.session.get('verify_phone')):
            user.is_verified = True
            user.temp_code = None
            user.save()
            del request.session['verify_phone']
            messages.success(request, 'حساب کاربریت تایید شد')
            return redirect('/')
        else:
            messages.warning(request, 'کد اشتباهه')
            return redirect(request.META.get('HTTP_REFERER'))


class VerifyResendCode(View):
    def post(self, request):
        if request.user.is_authenticated:
            if not request.user.is_verified:
                verify_code = randint(1111, 9999)
                request.session['verify_phone'] = verify_code
                send_verification_phone_sms_async(verify_code, request.user.phone)
                messages.success(request, f'کد فعالسازی برای {request.user.phone} ارسال شد')
                return redirect(request.META.get('HTTP_REFERER'))
            else:
                messages.info(request, 'شما تایید شده اید')
                return redirect('accounts:dashboard')
        else:
            messages.info(request, 'اول وارد حساب کاربریت شو')
            return redirect('accounts:login')


class LogoutView(View):
    def get(self, request):
        if request.user.is_authenticated:
            logout(request)
            messages.success(request, ' 😒زود برگرد')
            return redirect('accounts:login')


def forgot_password(request):
    if request.method == 'POST':
        phone = request.POST['phone']
        user = User.objects.filter(phone=phone).exists()
        if user:
            user = User.objects.get(phone=phone)
            reset_password_code = randint(111111, 999999)
            request.session['reset_password_session'] = reset_password_code
            user.temp_code = get_random_string(250)
            user.save()
            # send verify reset password sms here
            send_verification_phone_sms_async(reset_password_code, phone)
            messages.success(request, f'کد بازیابی رمز عبور برای شماره {user.phone} ارسال شد.')
            return redirect('accounts:reset-password', user.temp_code)
        else:
            messages.info(request, 'کاربری با این شماره پیدا نشد')
            return redirect(request.META['HTTP_REFERER'])
    return render(request, 'accounts/forgot_password.html')


def reset_password(request, user_temp_code):
    if request.method == 'POST':
        the_user = User.objects.get(temp_code__iexact=user_temp_code)

        reset_password_code = request.POST['reset_password_code']
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']
        if int(reset_password_code) == int(request.session.get('reset_password_session')):
            if password == confirm_password:
                the_user.set_password(password)
                the_user.temp_code = None
                the_user.save()
                del request.session['reset_password_session']
                messages.success(request, f'رمز عبور شما تغییر یافت')
                return redirect('accounts:login')
            else:
                messages.error(request, 'رمز عبور و تکرار رمز عبور مغایرت دارند')
                return redirect(request.META['HTTP_REFERER'])
        else:
            messages.warning(request, 'کد تایید اشتباه است')
            return redirect(request.META.get('HTTP_REFERER'))
    return render(request, 'accounts/reset_password.html',{'temp_code':user_temp_code})
