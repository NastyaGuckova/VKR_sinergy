from django.shortcuts import render, redirect,  get_object_or_404
from userprofile.models import *
from datetime import date, datetime, timedelta
from .models import *
from django.db.models import Q, Sum
from django.contrib import messages
from .excel_import import *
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

    

 


from openpyxl import load_workbook

from django.utils.timezone import localtime
def export_department_history_excel(department_id=5, filename="history_department_5.xlsx"):
    wb = Workbook()
    ws = wb.active
    ws.title = "История"

    # Заголовки
    headers = [
        "Дата",
        "Операция",
        "Количество",
        "Материал",
        "SAP",
        "Категория",
        "Остаток",
        "Ед",
        "Кто изменил",
        "Описание",
    ]

    ws.append(headers)

    for c in ws[1]:
        c.font = Font(bold=True)

    # Берём только нужный отдел
    histories = (
        History.objects
        .select_related("storage", "changed_by")
        .filter(storage__department_id=department_id)
        .order_by("changed_at")
    )

    for h in histories:
        s = h.storage

        ws.append([
            localtime(h.changed_at).strftime("%Y-%m-%d %H:%M:%S") if h.changed_at else "",
            h.operation or "",
            h.quantity or "",
            s.name if s else "",
            s.sap if s else "",
            s.category if s else "",
            s.quantity if s else "",
            s.unit if s else "",
            h.changed_by.username if h.changed_by else "",
            h.change_details or "",
        ])
    print(f"Экспортировано {len(histories)} записей из отдела {department_id} в файл {filename}")
    wb.save(filename)
    return filename



def get_cell_value(cell):
    """Возвращает значение ячейки или None, если пусто или 'н/д'"""
    value = cell.value
    if value in ["н/д", "Н/Д", "нд", "НД", None, "", "None"]:
        return None
    return str(value).strip() if isinstance(value, str) else value


def import_excel_to_django(file_path):
    wb = load_workbook(filename=file_path)
    ws = wb["Лист1"]

    headers = {}
    for col_idx, cell in enumerate(next(ws.rows)):
        header = cell.value.strip().upper() if cell.value else ""
        headers[header] = col_idx

    print("Обнаруженные заголовки:", headers.keys())

    dep = Department.objects.get(id=1)  # или другая логика получения департамента

    for row in ws.iter_rows(min_row=2):  # пропускаем первую строку
        try:
            manufacturer = get_cell_value(row[headers.get("ПРОИЗВОДИТЕЛЬ", -1)])
            name = get_cell_value(row[headers.get("НАИМЕНОВАНИЕ", -1)])
            quantity = get_cell_value(row[headers.get("КОЛИЧЕСТВО", -1)])
            sap = get_cell_value(row[headers.get("SAP-НОМЕР", -1)])
            serial = get_cell_value(row[headers.get("СЕРИЙНЫЙ НОМЕР", -1)])
            location = get_cell_value(row[headers.get("МЕСТО ХРАНЕНИЯ", -1)])
            min_stock = get_cell_value(row[headers.get("МИНИМАЛЬНЫЙ ЗАПАС", -1)])

            # Преобразования
            try:
                quantity = int(quantity) if quantity not in [None, ""] else 0
            except:
                quantity = 0

            try:
                min_stock = int(min_stock) if min_stock not in [None, ""] else 0
            except:
                min_stock = 0

            try:
                sap = int(sap) if sap and str(sap).isdigit() else sap
            except:
                pass

            # Создание записи
            Storage.objects.create(
                manufacturer=manufacturer,
                name=name,
                quantity=quantity,
                sap=sap,
                serial=serial,
                location=location,
                min_stock=min_stock,
                unit="шт",
                added_by=None,
                department=dep
            )
            print(f"Добавлено: {name}")

        except Exception as e:
            print(f"Ошибка при обработке строки: {e}")


def import_excel_to_django(file_path):
    wb = load_workbook(filename=file_path)
    ws = wb["Лист1"]

    headers = {}
    for col_idx, cell in enumerate(next(ws.rows)):
        header = cell.value.strip().upper() if cell.value else ""
        headers[header] = col_idx

    print("Обнаруженные заголовки:", headers.keys())

    dep = Department.objects.get(id=1)  # или другая логика получения департамента

    for row in ws.iter_rows(min_row=2):  # пропускаем первую строку
        try:
            manufacturer = get_cell_value(row[headers.get("ПРОИЗВОДИТЕЛЬ", -1)])
            name = get_cell_value(row[headers.get("НАИМЕНОВАНИЕ", -1)])
            quantity = get_cell_value(row[headers.get("КОЛИЧЕСТВО", -1)])
            sap = get_cell_value(row[headers.get("SAP-НОМЕР", -1)])
            serial = get_cell_value(row[headers.get("СЕРИЙНЫЙ НОМЕР", -1)])
            location = get_cell_value(row[headers.get("МЕСТО ХРАНЕНИЯ", -1)])
            min_stock = get_cell_value(row[headers.get("МИНИМАЛЬНЫЙ ЗАПАС", -1)])

            # Преобразования
            try:
                quantity = int(quantity) if quantity not in [None, ""] else 0
            except:
                quantity = 0

            try:
                min_stock = int(min_stock) if min_stock not in [None, ""] else 0
            except:
                min_stock = 0

            try:
                sap = int(sap) if sap and str(sap).isdigit() else sap
            except:
                pass

            # Создание записи
            Storage.objects.create(
                manufacturer=manufacturer,
                name=name,
                quantity=quantity,
                sap=sap,
                serial=serial,
                location=location,
                min_stock=min_stock,
                unit="шт",
                added_by=None,
                department=dep
            )
            print(f"Добавлено: {name}")

        except Exception as e:
            print(f"Ошибка при обработке строки: {e}")
#import_excel_to_django("E:\sensors1_actual\sensors\media\storage\Копия Склад Итог 06.06.xlsx")




def fixed_history_asy(file_path):
    wb = load_workbook(filename=file_path)
    ws = wb["Лист1"]

    # Чтение заголовков (регистронезависимо, убираем пробелы)
    headers = {}
    first_row = next(ws.rows)
    for col_idx, cell in enumerate(first_row):
        header = cell.value.strip().upper() if cell.value else ""
        headers[header] = col_idx

    print("Обнаруженные заголовки:", list(headers.keys()))

    # Фиксированная дата для всех записей
    fixed_datetime = datetime(2025, 6, 6)  # 06.06.2025 — будет сохранено как naive datetime

    for row in ws.iter_rows(min_row=2):
        try:
            def get_cell_value(key):
                idx = headers.get(key, -1)
                if idx == -1 or idx >= len(row):
                    return None
                val = row[idx].value
                return str(val).strip() if val is not None else None

            name = get_cell_value("НАИМЕНОВАНИЕ")
            quantity_raw = get_cell_value("КОЛИЧЕСТВО")
            user = User.objects.get(username='KrotkovKV')
            if not name:
                print("Пропущена строка: отсутствует наименование")
                continue

            # Преобразование количества
            try:
                quantity = int(float(quantity_raw)) if quantity_raw else 0
            except (ValueError, TypeError):
                quantity = 0

            # Поиск в Storage по точному совпадению наименования
            try:
                storage_item = Storage.objects.get(name=name)
            except Storage.DoesNotExist:
                print(f"Не найдено в Storage по наименованию: '{name}'")
                continue

            # Создание записи в истории
            History.objects.create(
                storage=storage_item,
                operation="приход",
                quantity=quantity,
                changed_at=fixed_datetime,  # именно datetime, не aware
                changed_by=User.objects.get(username='KrotkovKV'),
                change_details=f"Импорт из Excel от 06.06.2025: приход {quantity} ед."
            )
            print(f"Добавлена история для: {name} (количество: {quantity})")

        except Exception as e:
            print(f"Ошибка при обработке строки: {e}")

#fixed_history_asy("E:\sensors1_actual\sensors\media\storage\Копия Склад Итог 06.06.xlsx")

# Create your views here.
def Home(request):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")
    username = request.user.username
    u = User.objects.get(username=username)
    storage = Storage.objects.filter(department = u.userprofile.department).order_by('name')
    name = request.GET.get('name', None)
    sap = request.GET.get('sap', None)
    category = request.GET.get('category', None)
    manufactur = request.GET.get('manufa', None)
    serial = request.GET.get('ser_nomer', None)
    # Формирование базового QuerySet
    querysett = Storage.objects.filter(department = u.userprofile.department).order_by('name')

    # Применение фильтров (если запрос содержит параметры)
    if name  or sap or category or manufactur or serial:
        queryset = Storage.objects.filter(department = u.userprofile.department).order_by('name')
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
        
    chek_yellow = ''
    chek_red =  ''
    

    context = {
        'title': 'Storage. Склад',
        'chek_yelow': chek_yellow,
        'chek_red': chek_red,
        "storage":storage
    }
    
    if request.method =='POST':
        if request.POST['materialId'] != '' and request.POST['quantity'] != '' and  request.POST['quantity'] != 0:
            mat = Storage.objects.get(id = request.POST['materialId'])
            chek = int(mat.quantity) - int(request.POST['quantity'])
            print(chek)
            if chek < 0:
                messages.error(request, f'Невозможно списать, не хватает количества ')
                return redirect("../../../storage")    
            mat.quantity = int(mat.quantity) - int(request.POST['quantity'])
            today = datetime.today()
            mat.outgoing = today
            mat.save()
            hist = History(storage = mat, changed_by = u, change_details = f'Списание количества {request.POST['quantity']}. Комментарий: {request.POST['comm']}')
            hist.save()
            messages.success(request, f'Успешно списано')
            return redirect("../../../storage")    
    
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':  # Проверка на AJAX-запрос
        context = {
        'title': 'Storage. Склад',
        'chek_yelow': chek_yellow,
        'chek_red': chek_red,
        "storage":queryset
    }
        return render(request, 'searh_storage.html', {'tasks': queryset, 'yourname':u, 'context':context ,'title': 'Storage. Склад',})
    else:
        return render(request, 'home_storage.html', {'tasks': querysett, 'yourname':u, 'context':context ,'title': 'Storage. Склад',})
    
    
def Single_storage(request,id):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")
    username = request.user.username
    u = User.objects.get(username=username)
    storage = get_object_or_404(Storage, id=id)
    hist = History.objects.filter(storage = storage).order_by('-id')
    if request.method =='POST':
        if request.POST['quantity'] != '' and  request.POST['quantity'] != 0 :
            mat = Storage.objects.get(id = request.POST['materialId'])
            chek = int(mat.quantity) - int(request.POST['quantity'])
            print(chek)
            if chek < 0:
                messages.error(request, f'Невозможно списать, не хватает количества ')
                return redirect("../../../storage")    
            mat.quantity = int(mat.quantity) - int(request.POST['quantity'])
            today = datetime.today()
            mat.outgoing = today
            mat.save()
            hist = History(storage = mat, changed_by = u, change_details = f'Списание количества {request.POST['quantity']}. Комментарий: {request.POST['comm']}')
            hist.save()
            messages.success(request, f'Успешно списано')
            return redirect("../../../storage")    
        
    context = {
        'title': 'Storage. Склад',
        
    }    
    return render(request, 'single_storage.html', {'storage': storage, 'history':hist, 'yourname':u, 'context':context ,'title': 'Storage. Склад',})



 
def Edit_single_storage(request,id):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")
    username = request.user.username
    u = User.objects.get(username=username)
    storage = get_object_or_404(Storage, id=id)
    hist = History.objects.filter(storage = storage).order_by('-id')
    for item in hist:
        print(item)
    context = {
        'title': 'Storage. Измененние материала',
        
    } 
    original_data = {
        'name': storage.name,
        'manufacturer': storage.manufacturer,
        'quantity': storage.quantity,
        'sap': storage.sap,
        'serial': storage.serial,
        'location': storage.location,
    }

    if request.method == "POST":
        # Получаем новые данные из формы
        new_data = {
            'name': request.POST.get('name'),
            'manufacturer': request.POST.get('manufacturer'),
            'quantity': request.POST.get('quantity'),
            'sap': request.POST.get('sap'),
            'serial': request.POST.get('serial'),
            'location': request.POST.get('location'),
	        'comment' :	request.POST.get('comment')
        }

        # Сравниваем старые и новые значения
        changes = []
        for field in original_data:
            old_val = str(original_data[field])
            new_val = str(new_data[field])
            if old_val != new_val:
                changes.append(f"{field}: «{old_val}» → «{new_val}»")

        # Обновляем объект Material
        storage.name = new_data['name']
        storage.manufacturer = new_data['manufacturer']
        storage.quantity = new_data['quantity']
        if len(new_data['sap'])!= 0:
            storage.sap = new_data['sap']
        storage.serial = new_data['serial']
        storage.location = new_data['location']
        storage.comment = new_data['comment']
	
        storage.save()

        # Если были изменения — создаём запись в истории
        if changes:
            History.objects.create(
                storage=storage,
                changed_by=request.user,
                change_details="Изменены поля:\n" + "\n".join(changes),
            )
        return redirect("../../../storage/" + str(id))   
    
    print(request.POST)   
    return render(request, 'edit_storage.html', {'storage': storage, 'history':hist, 'yourname':u, 'context':context ,'title': 'Storage. Склад',})
    
                
    
def Delite_material(request,id):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")
    username = request.user.username
    u = User.objects.get(username=username)
    storage = get_object_or_404(Storage, id=id)
    storage.delete()
    return redirect("../../../storage")   
'''
def autocomplete_sap(request):
    query = request.GET.get('query', '')
    results = Storage.objects.filter(sap__icontains=query)  # SAP_number - поле в модели
    suggestions = [result.sap for result in results]
    return JsonResponse({'suggestions': suggestions})

def autocomplete_name(request):
    query = request.GET.get('query', '')
    results = Storage.objects.filter(name__icontains=query)  # name - поле в модели
    suggestions = [result.name for result in results]
    return JsonResponse({'suggestions': suggestions})
'''



# Create your views here.
def Add_material(request):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")
    username = request.user.username
    u = User.objects.get(username=username)
    
    if request.method =='POST':
        errors = []
        success = []
        
        print('1111')
        today = datetime.today()
        excel_file = request.FILES.get('excel_file')
        if not excel_file:
            # Если материалы добавляются без excel файла
            # Собираем все ключи, которые начинаются с "description_section"
            material_section = [key for key in request.POST if key.startswith('SAP_')]
            print(material_section)
            # Проходим по всем группам в material_section
            for key in material_section:
                group_number = key.split('_')[-1]  # Извлекаем номер группы
                chek = 0  

                # Получаем данные из request.POST
                sapp = request.POST.get(f'SAP_{group_number}', '').strip()
                name = request.POST.get(f'name_{group_number}', '').strip()
                quantity = request.POST.get(f'quantity_{group_number}', '0').strip()
                location = request.POST.get(f'location_{group_number}', '0').strip()
                unit = request.POST.get(f'unit_{group_number}', '').strip()
                comment = request.POST.get(f'com_{group_number}', '').strip()

                try:
                    quantity = int(quantity) if quantity else 0  # Преобразуем в число, если возможно
                except ValueError:
                    errors.append(f'Некорректное значение количества: {quantity}')
                    continue  # Пропускаем итерацию, если ошибка преобразования
                
                print(request.POST)  # Отладочный вывод

                # Если есть SAP и количество > 0, обновляем или добавляем запись
                if sapp and quantity > 0:
                    if  Storage.objects.filter(sap=sapp).exists():
                        mat = Storage.objects.get(sap=sapp)
                        mat.quantity += quantity
                        mat.save()
                        chek = 1
                        success.append(f'Количество материала с номером {sapp} добавлено. Новое количество {mat.quantity}.')
                        history = History(storage = mat,changed_by = u,change_details = f'Добавлено количество материала. Новое количество {mat.    quantity}.' )
                        history.save()
                # Если чек остался 0, значит, материал не был найден, пробуем создать новый
                if chek == 0 and sapp and name :
                    if not Storage.objects.filter(sap=sapp).exists():
                        mat = Storage(
                            sap=sapp,
                            name=name,
                            added_by=u,
                            comment=comment,
                            incoming=today,
                            quantity=quantity,
                            location=location,
                            department= u.userprofile.department,
                            unit=unit if unit else 'Шт.'
                        )
                        chek = 2
                        mat.save()
                        success.append(f'Новый материал {name} с номером SAP {sapp} успешно добавлен.')
                        history = History(storage = mat,changed_by = u,change_details = f'Создание материала с количеством {mat.quantity}.' )
                        history.save()

                if   (sapp and  chek == 0):
                    errors.append(f'Материал с наименованием {name} и SAP {sapp} не добавлен. Данные невалидны.')

                print(errors)
                print(success)
                # Добавляем каждое сообщение отдельно
            for error in errors:
                messages.error(request, error)

            for msg in success:
                messages.success(request, msg)

            return redirect("../../../storage")    
        else:
            print('222')
            # обработка excel файла 
            
            try:
                result_messages, summary = import_storage_from_excel(
                    excel_file,
                    added_by=u,
                    department=request.user.profile.department if hasattr(request.user, "profile") else None
                )
                for msg in result_messages:
                    messages.info(request, msg)
                messages.success(request, summary)
            except Exception as e:
                messages.error(request, f"Ошибка при обработке файла: {e}")
    context = {
        'title': 'Storage. Создание материала',
    }
    return render(request, 'add_material.html', {
        'yourname': u, 
        'context': context, 
        'media_root': settings.MEDIA_URL
    })
        
def Otchet(request,):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")
    username = request.user.username
    u = User.objects.get(username=username)
    if request.method =='POST':
            # 1. Получаем даты из запроса
        start_str = request.POST['date_start']
        end_str = request.POST['date_end']
        if not start_str or not end_str:
            return redirect("../../../storage")  

        start_date = parse_date(start_str)
        end_date = parse_date(end_str)
        if start_date > end_date:
            return redirect("../../../storage")  

        

        # 3. Получаем материалы этого департамента
        
        

           # Аннотируем материалы данными из History с защитой от NULL
        storages = Storage.objects.filter(department = u.userprofile.department).annotate(
            initial_qty=Sum(
                'histories__quantity',
                filter=Q(histories__changed_at__date__lt=start_date) &
                       Q(histories__quantity__isnull=False)
            ),
            incoming_qty=Sum(
                'histories__quantity',
                filter=Q(histories__changed_at__date__range=[start_date, end_date]) &
                       Q(histories__operation='приход') &
                       Q(histories__quantity__isnull=False)
            ),
            outgoing_qty=Sum(
                'histories__quantity',
                filter=Q(histories__changed_at__date__range=[start_date, end_date]) &
                       Q(histories__operation='списание') &
                       Q(histories__quantity__isnull=False)
            )
        )
        print(storages)
        # Создаём Excel
        wb = Workbook()
        ws = wb.active
        ws.title = "Обороты и остатки"

        # Заголовок
        ws.merge_cells('A1:I1')
        ws['A1'] = "Ведомость оборотов и остатков"
        ws['A1'].font = Font(bold=True, size=16)
        ws['A1'].alignment = Alignment(horizontal='center', vertical='center')

        ws.merge_cells('A2:I2')
        ws['A2'] = f"Период: {start_date} — {end_date}"
        ws['A2'].alignment = Alignment(horizontal='center')

        ws.append([])  # пустая строка

        # Заголовки таблицы
        headers = [
            "№ п/п", "Наименование", "SAP-номер", "Категория", "ЕИ",
            "Остаток на начало периода", "Приход", "Расход", "Остаток на конец периода"
        ]
        ws.append(headers)
        for col in range(1, len(headers) + 1):
            cell = ws.cell(row=4, column=col)
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal='center')

        # Заполняем строки
        for idx, item in enumerate(storages, start=1):
            # Безопасное получение значений (None → 0)
            initial_qty = item.initial_qty or 0
            incoming_total = item.incoming_qty or 0
            outgoing_total = item.outgoing_qty or 0
            ending_qty = initial_qty + incoming_total - outgoing_total
           
            ws.append([
                idx,
                item.name,
                item.sap or "",
                item.category,
                item.unit,
                initial_qty,
                incoming_total,
                outgoing_total,
                ending_qty
            ])

        # Автоподбор ширины
        for col in range(1, len(headers) + 1):
            ws.column_dimensions[get_column_letter(col)].auto_size = True

        # Подготовка ответа
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        filename = f"Ведомость_оборотов_{start_date}_по_{end_date}.xlsx"
        safe_filename = quote(filename, encoding='utf-8')
        response['Content-Disposition'] = f'attachment; filename="{safe_filename}"; filename*=UTF-8\'\'{safe_filename}'

        wb.save(response)
        return response
        
    context = {
        'title': 'Storage. Отчёты',
    }    
    
    return render(request, 'otchet.html', { 'yourname':u, 'context':context ,'title': 'Storage. Склад',})
    