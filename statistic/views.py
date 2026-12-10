'''
querysett = Storage.objects.filter(department = u.userprofile.department).order_by('-id')
# Применение фильтров (если запрос содержит параметры)
if name  or sap or category or manufactur or serial:
    queryset = Storage.objects.filter(department = u.userprofile.department).order_by('-id')
    if name:
        queryset = queryset.filter(name__iregex=name)
    if sap:
        queryset = queryset.filter(sap__icontains=sap)
    if category:
        queryset = queryset.filter(category__iregex=category)
    if manufactur:
        queryset = queryset.filter(manufacturer__icontains=manufactur)
    if serial:
        queryset = queryset.filter(serial__icontains=serial)    
    queryset = queryset.distinct()
else:
    queryset =  querysett
# Пример объединения запросов (OR-условия)
combined_query = request.GET.get('combined_query', None)
if combined_query:
    conditions = json.loads(combined_query)  # Ожидается JSON-строка
    query = Q()
    for condition in conditions:
        field = condition.get('field')
        value = condition.get('value')
        lookup = condition.get('lookup', 'exact')  # По умолчанию точное совпадение
        if field and value:
            query |= Q(**{f"{field}__{lookup}": value})
    queryset = queryset.filter(query)
    
'''   
    



from django.shortcuts import render, redirect,  get_object_or_404
from userprofile.models import *
from datetime import date, datetime, timedelta
from .models import *
from django.db.models import Q
from django.contrib import messages
import json
from django.conf import settings
import os

def Home_statistic(request):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")
    username = request.user.username
    u = User.objects.get(username=username)
    
    '''
    name = request.GET.get('name', None)
    sap = request.GET.get('sap', None)
    category = request.GET.get('category', None)
    manufactur = request.GET.get('manufa', None)
    serial = request.GET.get('ser_nomer', None)
    '''
    # Формирование базового QuerySet

    stat = Statistics.objects.filter(dapartment = u.userprofile.department).order_by('-datetiim')[:50]
    print(stat)
    context = {
        'title': 'Статистика',
        
        
    }
    
    
    
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':  # Проверка на AJAX-запрос
        context = {
        'title': 'Статистика',
        
    }
        return render(request, 'searh_storage.html', { 'yourname':u, 'context':context ,'title': 'Storage. Склад', 'statistic':stat })
    else:
        return render(request, 'home_statistic.html', { 'yourname':u, 'context':context ,'title': 'Storage. Склад', 'statistic':stat })
    
    