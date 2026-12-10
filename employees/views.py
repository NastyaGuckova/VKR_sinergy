from django.shortcuts import render, redirect
from userprofile.models import *
from datetime import datetime, timedelta

# Create your views here.
def Home_employees(request):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")
    username = request.user.username
    u = User.objects.get(username=username)
    
    users_in_department = User.objects.filter(userprofile__department=u.userprofile.department)
    for item in users_in_department:
        print(item.username + ' ' + item.first_name)
    
    # Получение данных об отпусках
    vacations = []
    for user in users_in_department:
        user_vacations = Vacation.objects.filter(user=user.userprofile)
        for vacation in user_vacations:
            color = vacation.get_color()
            if color:  # Только если статус позволяет отображение
                start_datetime = datetime.combine(vacation.date_start, datetime.min.time())
                end_datetime = datetime.combine(vacation.date_end, datetime.min.time())
                vacations.append({
                    'category': user.first_name,
                    'start': start_datetime.timestamp() * 1000,  # Преобразование в миллисекунды
                    'end': end_datetime.timestamp() * 1000,  # Преобразование в миллисекунды
                    'task': 'Отпуск',
                    'columnSettings': {"fill": color}
                })
    
    context = {
        'title': 'Personal. Управление сотрудниками',
        'vacations': vacations
    }
    return render(request, 'home_employees.html', {
        'yourname': u, 
        'context': context, 
    })
    
     
'''
def vacation_list(request):
    vacations = Vacation.objects.all()
    conflicts = {}
    for vacation in vacations:
        conflicting_vacations = vacation.get_conflicting_vacations()
        if conflicting_vacations.exists():
            conflicts[vacation] = conflicting_vacations
    return render(request, 'vacation_list.html', {'vacations': vacations, 'conflicts': conflicts})

'''