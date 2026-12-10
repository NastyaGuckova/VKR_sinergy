from django.shortcuts import render,redirect
from django.contrib.auth.views import PasswordChangeView, PasswordChangeDoneView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import *
from .form import CustomPasswordChangeForm
from .forms import *
from django.contrib import auth
import datetime
from statistic.models import Statistics 
from django.contrib import messages

#321456987a
userloginform = UserLoginForm()                

def user_login (request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        card_number = request.POST.get('card_number', '').strip()

        # === 1. Попытка входа по карте ===
        if card_number:
            try:
                profile = UserProfile.objects.select_related('user').get(card_number=card_number)
                user = profile.user
                if not user.is_active:
                    messages.error(request, "Пользователь не активен.")
                    return render(request, 'login.html')
            except UserProfile.DoesNotExist:
                messages.error(request, "Неверный код карты.")
                return render(request, 'login.html',{'userloginform': userloginform})

        # === 2. Попытка входа по логину/паролю ===
        elif username and password:
            user = auth.authenticate(username=username, password=password)
            if user is None:
                messages.error(request, "Неверный логин или пароль.")
                return render(request, 'login.html',{'userloginform': userloginform})

            if not user.is_active:
                messages.error(request, "Пользователь не активен.")
                return render(request, 'login.html',{'userloginform': userloginform})

            # 🔒 Проверка: если у пользователя есть card_number и он НЕ id=9 → запрет входа по паролю!
            try:
                user_profile = UserProfile.objects.get(user=user)
                if user_profile.card_number and user.id != 9:
                    messages.error(request, "У вас подключена авторизация по карте. Войдите с помощью карты.")
                    return render(request, 'login.html',{'userloginform': userloginform})
            except UserProfile.DoesNotExist:
                # Если профиля нет — разрешаем вход (например, для суперпользователя без профиля)
                pass

        else:
            messages.error(request, "Введите логин и пароль или используйте карту.")
            return render(request, 'login.html',{'userloginform': userloginform})

        # === 3. Успешная авторизация — логиним ===
        auth.login(request, user)
        try:
            userprofile = UserProfile.objects.get(user=user)

            if userprofile.home_page:
                return redirect('../' + userprofile.home_page)
            else:
                return redirect("/")
        except UserProfile.DoesNotExist:
            # На случай, если профиля нет — просто редирект на главную
            return redirect("/")

    # GET-запрос
    return render(request, 'login.html', {'userloginform': userloginform})


'''
user = auth.authenticate(username=username, password=password)
        if user is not None and user.is_active:
            auth.login(request, user)
            userprofile = UserProfile.objects.get(user = user)
            
            dep = Department.objects.get(name = userprofile.department.name)
            add_statistic = Statistics(operation = "Авторизация", dapartment = dep, user = user)
            add_statistic.save()
            
            if userprofile.home_page != None:
                return redirect('../../../'+ userprofile.home_page)
            else:
                return redirect("/")
        else:

            return render(request, 'login.html', {'userloginform': userloginform})

    else:
        return render(request, 'login.html', {'userloginform': userloginform})

'''

def Home_user(request):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")
    username = request.user.username
    u = User.objects.get(username=username)
    
    
    
    context = {
        'title': 'Profile. ' ,
    }
    return render(request, 'home_profile.html', {
        'yourname': u, 
        'context': context, 
    })



class CustomPasswordChangeView(LoginRequiredMixin, PasswordChangeView):
    template_name = 'password_change.html'
    form_class = CustomPasswordChangeForm  # Указываем нашу кастомную форму
    success_url = reverse_lazy('accounts:password_change_done')
    def form_valid(self, form):
        form.save()  # Сохраняем новый пароль
        return super().form_valid(form)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user  # Передаём пользователя в форму
        return kwargs
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = "Profile. Смена пароля"
        context['yourname'] =   self.request.user
        return context

class CustomPasswordChangeDoneView(LoginRequiredMixin, PasswordChangeDoneView):
    
    template_name = 'password_change_done.html'
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = "Profile. Смена пароля"
        context['yourname'] =   self.request.user
        return context
    
def Edit_homepage(request):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")
    username = request.user.username
    u = User.objects.get(username=username)
    
    if request.method == 'POST':
        user = UserProfile.objects.get(user= u)
        user.home_page = request.POST['home_page']
        user.save()
        return redirect('../../userpofile/edit_homepage/' )
    context = {
        'title': 'Profile. Смена домашней страницы ' ,
    }
    return render(request, 'edit_homepage.html', {
        'yourname': u, 
        'context': context, 
    })    

def My_vacation(request):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")
    username = request.user.username
    u = User.objects.get(username=username)
    today = datetime.date.today()
    vacations = Vacation.objects.filter(user = u.userprofile, date_end__gte = today)
    if request.method == 'POST':
        # Собираем все ключи, которые начинаются с "description_section"
        vacation_section = [key for key in request.POST if key.startswith('datestart')]

        # Проходим по всем группам
        for key in vacation_section:
            group_number = key.split('_')[-1]  # Получаем номер группы (например, "1")

            # Получаем данные для текущей группы
            date_start = request.POST.get(f'datestart_{group_number}')
            date_end = request.POST.get(f'dateend_{group_number}')


            # Проверяем, что все поля группы заполнены
            if  date_start and date_end:
                vacation =Vacation(user=u.userprofile, date_start = date_start ,  date_end = date_end, status='На утверждении')
                vacation.save()
        return redirect('../../userpofile/my_vacation/' )
    context = {
        'title': 'Profile. Мои отпуска ' ,
    }
    return render(request, 'my_vacation.html', {
        'vacations': vacations,
        'yourname': u, 
        'context': context, 
    })    