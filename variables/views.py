from django.shortcuts import render, redirect,  get_object_or_404
from userprofile.models import *
from datetime import date, datetime, timedelta
from .models import *
from django.db.models import Q, Sum
from django.contrib import messages
from django.db.models import Prefetch
import json
from django.conf import settings
from openpyxl import load_workbook
import os
from django.utils.dateparse import parse_date
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter
from django.http import HttpResponse
from urllib.parse import quote
from .search import *
from .add_variebles import *
from django.http import JsonResponse
#'extremetourism@mail.ru';
def Home_variables(request):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")
    
    



   

    u = request.user  # проще, чем User.objects.get

    queryset_with_history =get_filtered_variables(request)

    # Подготавливаем контекст
    context = {
        'title': 'Variables. Временные переменные',
        'variables': queryset_with_history,
        'yourname': u,
    }

    if request.method == 'POST':
        if 'name' in request.POST:
            Add_variables(request, u, context)
        if 'new_value' in request.POST:
            variable = get_object_or_404(Variable, pk=request.POST.get('id_varieble'))
            new_value = request.POST.get('new_value')
            reason_text = request.POST.get('reason')
            reason_file = request.FILES.get('reason_file')

            # Сохраняем старое значение
            old_value = variable.set_value

            # Обновляем переменную
            variable.set_value = new_value
            variable.changed_by = request.user
            variable.save()

            # Создаём историю
            ChangeLog.objects.create(
                variable=variable,
                old_value=old_value,
                new_value=new_value,
                reason_text=reason_text,
                reason_file=reason_file,
                changed_by=request.user
        )
        if 'location_project_edit' in request.POST:
            variable = get_object_or_404(Variable, pk=request.POST.get('id_varieble'))

            unit = request.POST.get('new_unit')
            name_new = request.POST.get('new_name12')
            assignment = request.POST.get('assignment')
            initial_value = request.POST.get('initial_value')
            new_value = request.POST.get('new_value1')
            
            location_project = request.POST.get('location_project_edit')

            # 👉 Сохраняем старые значения
            old_data = {
                "name": variable.name,
                "unit": variable.unit,
                "assignment": variable.assignment,
                "location_project": variable.location_project,
                "initial_value": str(variable.initial_value),
                "set_value": str(variable.set_value),
            }

            changes = []

            # 👉 Проверяем изменения
            if name_new != old_data["name"]:
                changes.append(f"Название: '{old_data['name']}' → '{name_new}'")

            if unit and unit != old_data["unit"]:
                changes.append(f"Ед. изм.: '{old_data['unit']}' → '{unit}'")

            if assignment != old_data["assignment"]:
                changes.append(f"Назначение: '{old_data['assignment']}' → '{assignment}'")

            if location_project != old_data["location_project"]:
                changes.append(f"Локация: '{old_data['location_project']}' → '{location_project}'")

            if initial_value != old_data["initial_value"]:
                changes.append(f"Начальное значение: '{old_data['initial_value']}' → '{initial_value}'")

            

            # 👉 Обновляем модель
            if unit:
                variable.unit = unit

            variable.name = name_new
            variable.assignment = assignment
            variable.location_project = location_project
            variable.initial_value = initial_value
            variable.save()

            # 👉 Формируем финальную причину
            auto_reason = "; ".join(changes)
            reason_text = ""
            final_reason =''
            if auto_reason:
                if reason_text:
                    final_reason = f"{reason_text} | Изменения: {auto_reason}"
                else:
                    final_reason = f"Изменения: {auto_reason}"

            # 👉 Создаём историю ТОЛЬКО если есть изменения
            if changes:
                ChangeLog.objects.create(
                    variable=variable,
                    old_value=old_data["set_value"],
                    new_value=new_value if new_value else old_data["set_value"],
                    reason_text=final_reason,
                    changed_by=request.user,
                    is_edit=True
                )
        if 'restore-form' in request.POST:
            variable = get_object_or_404(Variable, pk=request.POST.get('id_varieble'))
            print(variable)
            if  variable.set_value != variable.initial_value:
                old_value = variable.set_value
                variable.set_value = variable.initial_value
                variable.changed_by = request.user
                variable.save()

                ChangeLog.objects.create(
                    variable=variable,
                    old_value=old_value,
                    new_value=variable.initial_value,
                    reason_text="Восстановление начального значения",
                    changed_by=request.user
                )
        if 'archive-form' in request.POST:
            variable = get_object_or_404(
                Variable,
                pk=request.POST.get('id_variable')
            )

            # что выбрал пользователь
            initial_source = request.POST.get('initial_source')  # 'current' | 'set'

            # ---- СОХРАНЯЕМ СТАРЫЕ ЗНАЧЕНИЯ ----
            old_status = "Архивная" if variable.is_done else "Активная"
            old_initial_value = variable.initial_value

            # ---- МЕНЯЕМ СТАТУС ----
            variable.is_done = not variable.is_done

            # ---- ЕСЛИ УХОДИМ В АРХИВ — ОБНОВЛЯЕМ initial_value ----
            if variable.is_done:
                if initial_source == 'current':
                    variable.initial_value = variable.current_value
                elif initial_source == 'set':
                    variable.initial_value = variable.set_value

            variable.save()

            # ---- ЛОГ ----
            new_status = "Архивная" if variable.is_done else "Активная"

            reason_text = (
                "Переменная перемещена в архив"
                if variable.is_done
                else "Переменная восстановлена из архива"
            )

            value_change_info = ""
            if variable.is_done and old_initial_value != variable.initial_value:
                value_change_info = (
                    f" (начальное значение изменено: "
                    f"{old_initial_value} → {variable.initial_value})"
                )

            ChangeLog.objects.create(
                variable=variable,
                old_value=old_status,
                new_value=new_status,
                reason_text=reason_text + value_change_info,
                changed_by=request.user
            )
        # После сохранения можно редиректить на ту же страницу
        return redirect(request.path_info)
    # Определяем, AJAX это или нет
    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'

   

    if is_ajax:
        # Возвращаем ТОЛЬКО часть HTML (результаты поиска)
        return render(request, 'searh_variables.html', { 'yourname':u, 'context':context ,'title': 'Variables. Врменные переменные',})
    else:
        # Полная страница
        return render(request, 'home_variables.html', { 'yourname':u, 'context':context ,'title': 'Variables. Временные переменные',})

def Archive_variables(request):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")
    
    



   

    u = request.user  # проще, чем User.objects.get

    queryset_with_history =get_archive_filtered_variables(request)

    # Подготавливаем контекст
    context = {
        'title': 'Variables. Архив',
        'variables': queryset_with_history,
        'yourname': u,
    }

    if request.method == 'POST':
        if 'name' in request.POST:
            Add_variables(request, u, context)
       
        
        if 'archive-form' in request.POST:
            
            variable = get_object_or_404(
                Variable,
                pk=request.POST.get('id_variable')
            )
            print(variable)
            # что выбрал пользователь
            initial_source = request.POST.get('initial_source')  # 'current' | 'set'

            # ---- СОХРАНЯЕМ СТАРЫЕ ЗНАЧЕНИЯ ----
            old_status = "Архивная" if variable.is_done else "Активная"
            old_initial_value = variable.initial_value

            # ---- МЕНЯЕМ СТАТУС ----
            variable.is_done = not variable.is_done

            # ---- ЕСЛИ УХОДИМ В АРХИВ — ОБНОВЛЯЕМ initial_value ----
            if variable.is_done:
                if initial_source == 'current':
                    variable.initial_value = variable.current_value
                elif initial_source == 'set':
                    variable.initial_value = variable.set_value

            variable.save()

            # ---- ЛОГ ----
            new_status = "Архивная" if variable.is_done else "Активная"

            reason_text = (
                "Переменная перемещена в архив"
                if variable.is_done
                else "Переменная восстановлена из архива"
            )

            value_change_info = ""
            if variable.is_done and old_initial_value != variable.initial_value:
                value_change_info = (
                    f" (начальное значение изменено: "
                    f"{old_initial_value} → {variable.initial_value})"
                )

            ChangeLog.objects.create(
                variable=variable,
                old_value=old_status,
                new_value=new_status,
                reason_text=reason_text + value_change_info,
                changed_by=request.user
            )
        # После сохранения можно редиректить на ту же страницу
        return redirect('../../../variables/archive/')
    # Определяем, AJAX это или нет
    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'

   

    if is_ajax:
        # Возвращаем ТОЛЬКО часть HTML (результаты поиска)
        return render(request, 'searh_variables.html', { 'yourname':u, 'context':context ,'title': 'Variables. Архив',})
    else:
        # Полная страница
        return render(request, 'archive_variables.html', { 'yourname':u, 'context':context ,'title': 'Variables. Архив',})
                

def variable_detail_ajax(request, pk):
    variable = get_object_or_404(
        Variable.objects.select_related('changed_by'),
        pk=pk
    )

    changes = variable.change_logs.select_related('changed_by')
    print( variable)
    return JsonResponse({
        "id": variable.id,
        "name": variable.name,
        "unit": variable.unit,
        "assignment": variable.assignment,
        "initial_value": variable.initial_value,
        "set_value": variable.set_value,
        "location_project": variable.location_project,
        "changed_at": variable.changed_at.strftime("%d.%m.%Y %H:%M"),
        "changed_by": variable.changed_by.first_name if variable.changed_by else "—",

        "history": [
            {
                "date": c.changed_at.strftime("%d.%m.%Y %H:%M"),
                "user": c.changed_by.first_name if c.changed_by else "—",
                "old_value": c.old_value,
                "new_value": c.new_value,
                "reason_text": c.reason_text,
                "reason_file": c.reason_file.url if c.reason_file else None,
                "is_edit": c.is_edit,
            }
            for c in changes
        ]
    })         