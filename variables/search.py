# variables/search.py

from django.db.models import Q, Prefetch
from .models import Variable, ChangeLog
import json


def generate_variants(text: str):
    mapping = {
        'a': ['a', 'а'], 'а': ['a', 'а'],
        'c': ['c', 'с'], 'с': ['c', 'с'],
        'e': ['e', 'е'], 'е': ['e', 'е'],
        'o': ['o', 'о'], 'о': ['o', 'о'],
        'p': ['p', 'р'], 'р': ['p', 'р'],
        'x': ['x', 'х'], 'х': ['x', 'х'],
        'y': ['y', 'у'], 'у': ['y', 'у'],
        'k': ['k', 'к'], 'к': ['k', 'к'],
        'm': ['m', 'м'], 'м': ['m', 'м'],
        't': ['t', 'т'], 'т': ['t', 'т'],
        'b': ['b', 'в'], 'в': ['b', 'в'],
        'h': ['h', 'н'], 'н': ['h', 'н'],
    }

    variants = ['']

    for char in text.lower():
        new_variants = []
        for v in variants:
            for replacement in mapping.get(char, [char]):
                new_variants.append(v + replacement)
        variants = new_variants

    # защита от взрыва вариантов 😏
    return variants[:50]


def get_filtered_variables(request):
    """
    Возвращает queryset переменных с историей, отфильтрованный по GET-параметрам.
    """

    searh_name = request.GET.get('value', '').strip()
    searh_project = request.GET.get('project', '').strip()
    searh_appointment = request.GET.get('appointment', '').strip()
    combined_query = request.GET.get('combined_query', None)

    has_simple_filter = searh_name or searh_project or searh_appointment
    has_combined_filter = combined_query is not None

    base_queryset = Variable.objects.filter(is_done=False).order_by('-changed_at')

    if has_simple_filter or has_combined_filter:
        queryset = base_queryset

        # 🔥 NAME (value) — с мульти-язычным поиском
        if searh_name:
            variants = generate_variants(searh_name)
            q = Q()
            for v in variants:
                q |= Q(name__icontains=v)
            queryset = queryset.filter(q)

        # 🔥 PROJECT — тоже с мульти-язычным поиском
        if searh_project:
            variants = generate_variants(searh_project)
            q = Q()
            for v in variants:
                q |= Q(location_project__icontains=v)
            queryset = queryset.filter(q)

        # ❄️ обычный поиск (как был)
        if searh_appointment:
            queryset = queryset.filter(assignment__icontains=searh_appointment)

        # combined_query (оставляем как есть)
        if has_combined_filter:
            try:
                conditions = json.loads(combined_query)
                query = Q()
                for cond in conditions:
                    field = cond.get('field')
                    value = cond.get('value')
                    if field and value:
                        lookup = cond.get('lookup', 'icontains')
                        query |= Q(**{f"{field}__{lookup}": value})
                queryset = queryset.filter(query)
            except (ValueError, TypeError):
                pass

        queryset = queryset.distinct()
    else:
        queryset = base_queryset

    # >>> ИСТОРИЯ <<<
    queryset_with_history = Variable.objects.filter(
        pk__in=[v.pk for v in queryset]
    ).prefetch_related(
        Prefetch(
            'change_logs',
            queryset=ChangeLog.objects.order_by('-changed_at'),
            to_attr='latest_logs'
        )
    ).order_by('-changed_at')

    for var in queryset_with_history:
        var.last_change = next(
            (log for log in var.latest_logs if not log.is_edit),
            None
        )

    return queryset_with_history

def get_archive_filtered_variables(request):
    """
    Возвращает queryset переменных с историей, отфильтрованный по GET-параметрам.
    """
    

     # Получаем параметры поиска
    searh_name = request.GET.get('value', '').strip()
    searh_project = request.GET.get('project', '').strip()
    searh_appointment = request.GET.get('appointment', '').strip()
    combined_query = request.GET.get('combined_query', None)

    # Определяем, есть ли вообще фильтрация
    has_simple_filter = searh_name or searh_project or searh_appointment
    has_combined_filter = combined_query is not None

    # Базовый queryset (все переменные)
    base_queryset = Variable.objects.filter(is_done=True).order_by('-changed_at')

    # Выбираем, какой queryset использовать
    if has_simple_filter or has_combined_filter:
        queryset = base_queryset

        # Применяем простые фильтры
        if searh_name:
            queryset = queryset.filter(name__icontains=searh_name)  # лучше icontains вместо iregex
        if searh_project:
            queryset = queryset.filter(location_project__icontains=searh_project)
        if searh_appointment:
            queryset = queryset.filter(assignment__icontains=searh_appointment)

        # Применяем combined_query (OR-условия)
        if has_combined_filter:
            try:
                conditions = json.loads(combined_query)
                query = Q()
                for cond in conditions:
                    field = cond.get('field')
                    value = cond.get('value')
                    if field and value:
                        lookup = cond.get('lookup', 'icontains')
                        query |= Q(**{f"{field}__{lookup}": value})
                queryset = queryset.filter(query)
            except (ValueError, TypeError):
                pass  # игнорируем битый JSON

        queryset = queryset.distinct()
    else:
        queryset = base_queryset

    # >>> ДОБАВЛЯЕМ ИСТОРИЮ ко ВСЕМУ queryset <<<
    from django.db.models import Prefetch
    queryset_with_history = Variable.objects.filter(
        pk__in=[v.pk for v in queryset]
    ).prefetch_related(
        Prefetch(
            'change_logs',
            queryset=ChangeLog.objects.order_by('-changed_at'),
            to_attr='latest_logs'
        )
    ).order_by('-changed_at')

    for var in queryset_with_history:
        var.last_change = next(
        (log for log in var.latest_logs if not log.is_edit),
        None
    )


    return queryset_with_history