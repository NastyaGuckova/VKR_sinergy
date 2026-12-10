from django.contrib import messages
from .models import *
from django.shortcuts import render, redirect,  get_object_or_404
from django.urls import reverse
from django.utils.safestring import mark_safe
def Add_variables(request, u, context):
    name = request.POST.get('name', '').strip()
    assignment = request.POST.get('assignment', '').strip()
    initial_value = request.POST.get('initial_value', '').strip()
    unit = request.POST.get('unit', '').strip()
    project = request.POST.get('project', '').strip()
    process_stastion = request.POST.get('process_station', '').strip()
    initial_value_new = request.POST.get('initial_value_new', '').strip()
    if not all([name, assignment, initial_value, project, process_stastion]):
        messages.error(request, "Все обязательные поля должны быть заполнены.")
        return render(
            request,
            'home_variables.html',
            {
                'yourname': u,
                'context': context,
                'title': 'Variables. Временные переменные',
            }
        )

    # 🔹 ПРОВЕРКА НА СУЩЕСТВОВАНИЕ
    existing_variable = Variable.objects.filter(name__iexact=name).first()

    if existing_variable:
        messages.success(request,
    mark_safe(
        f'Переменная уже существует. Переменная возвращена из архива '
        
    ))
        existing_variable.is_done = False
        existing_variable.initial_value = initial_value
        existing_variable.set_value = initial_value_new
        existing_variable.assignment = assignment
        existing_variable.unit = unit
        existing_variable.save()
        print(f"Переменная с таким именем уже есть. : {existing_variable.id}")
        ChangeLog.objects.create(
                variable=existing_variable,
                old_value=initial_value,
                new_value=initial_value_new,
                reason_text=request.POST.get('reason_value', '').strip(),
                
                changed_by=request.user
        )
        context['open_variable_id'] = existing_variable.id
        return redirect('/variables')

    # 🔹 СОЗДАНИЕ
    variable = Variable.objects.create(
        name=name,
        assignment=assignment,
        initial_value=initial_value,
        set_value=initial_value_new,
        unit=unit,
        location_project= str(process_stastion)+ ' : ' + str(project) ,
        changed_by=request.user
    )
    ChangeLog.objects.create(
                variable=variable,
                old_value=initial_value,
                new_value=initial_value_new,
                reason_text=request.POST.get('reason_value', '').strip(),
                
                changed_by=request.user
        )
    messages.success(request, "Переменная успешно добавлена!")

    #  редирект с id новой переменной
    return redirect(f"../../../variables?open_variable={variable.id}")