from django.shortcuts import render, redirect
from .models import *
import datetime
from fpdf import FPDF
from .func import *
import openpyxl
from openpyxl.styles import PatternFill 
import os
import random
import threading
from django.db.models import F
import smtplib      
from email.mime.multipart import MIMEMultipart      # Многокомпонентный объект
from email.mime.text import MIMEText
from django.conf import settings
from datetime import date
import io
from userprofile.models import *

'''
def txt():
    
    with io.open("E:\sensors\sensors\sample.txt", "r", encoding='utf-8') as file:
        date_obj = date(2024, 5, 19) 
        date_obj2 = date(2024, 6, 19) 
        before = 30
        i = 2
        equi = Equipment(name = 'ВО' + str(i), time = 30, big_name = 'Вагоноопрокидыватель' + str(i))
        equi.save()
        for line in file:
            print(line.strip())
            sens = Sensor(name = line.strip(), date = date_obj, date_next = date_obj2, before_date = before, equipment =equi)
            sens.save()
            
'''          

def fix():
    today = datetime.date.today()
    sens = Sensor.objects.all()
    for senso in sens:
        import random

        random_number = random.randint(10, 20)
        print(random_number)
        senso.date_next = senso.date_next - datetime.timedelta(days=random_number)
        senso.save()
        print("готов")
        
    

#fix()

def excel():
    sens = Sensor.objects.all()
    sh = openpyxl.load_workbook('датчики.xlsx')
    sheet = sh['111']
    index = 2
    sheet['A1'].value = 'Категория'
    sheet['B1'].value = 'Наименование'
    sheet['C1'].value = 'Последня проверка'
    sheet['D1'].value = 'Комментарий'
    sheet['E1'].value = 'Проверил'
    sheet['F1'].value = 'Следующая проверка'
    for item in sens:
        index_str = str(index)
        
        sheet['A' + index_str].value = str(item.equipment)
        sheet['B' + index_str].value = item.name
        sheet['C' + index_str].value = item.date
        sheet['D' + index_str].value = item.comm
        sheet['E' + index_str].value = item.user
        sheet['F' + index_str].value = item.date_next
        index= index + 1    
         
    #sh.save('датчики.xlsx') 

#excel()

def clean ():
    sens = Sensor.objects.all()
    today = datetime.date.today()
    for item in sens:
        print(item)
        item.date = today 
        item.comm = ''
        item.date_next = today + datetime.timedelta(days=item.before_date )
        item.save()
        
# app2/views.py или app2/models.py


def Timer():
    
    #2102259
    threading.Timer(3600, Timer).start()   
    print('работает')
    today = datetime.date.today()
    if datetime.datetime.now().hour == 8:
        two_days = today + datetime.timedelta(days = 3)
        print(two_days)
        sens2 = Sensor.objects.filter(date_next = two_days )
        print(sens2)
        html = f'''\
            <html>
            <body>
        '''
        print(len(sens2))
        if len(sens2) != 0:
            html = html + f'''\
                <p>Через 2 дня {two_days} запланирована проверка датчиков ({len(sens2)} датчиков):</h>
                <table style="border-collapse: collapse; width: 75%;" >
                <tbody>
                    <tr>
                        <th style="border: 1px solid black;">Оборудование</th>
                        <th style="border: 1px solid black;">Датчик</th>
                    </tr>
            '''    
            for item in sens2:
                html = html +  f'''\
                    <tr>
                        <td style="border: 1px solid black; padding: 3px;">{item.equipment}</td>
                        <td style="border: 1px solid black; padding: 3px;">{item.name}</td>
                    </tr>
                '''
            html = html + f'''\
                </tbody>
                </table>
                '''    
        sens0 = Sensor.objects.filter(date_next = today  )
        if len(sens0) != 0:
            html = html + f'''\
                <h2>Сегодня {today} запланирована проверка датчиков {len(sens0)}:</h2>
                <table style="border-collapse: collapse; >
                <tbody>
                    <tr>
                        <th style="border: 1px solid black;">Оборудование</th>
                        <th style="border: 1px solid black;">Датчик</th>
                    </tr>
            '''
            for item in sens0:
                html = html +  f'''\
                    <tr>
                        <td style="border: 1px solid black; padding: 3px;">{item.equipment}</td>
                        <td style="border: 1px solid black; padding: 3px;">{item.name}</td>
                    </tr>
                '''
            html = html + f'''\
                </tbody>
                </table>
                '''    
        sens = Sensor.objects.filter(date_next__lt= today )
        if len(sens) != 0:
            html = html + f'''\
                <h2>Пропущена дата проверка датчиков {len(sens)}:</h2>
                <table style="border-collapse: collapse; >
                <tbody>
                    <tr>
                        <th style="border: 1px solid black;">Оборудование</th>
                        <th style="border: 1px solid black;">Датчик</th>
                        <th style="border: 1px solid black;">Было запланировано на</th>
                    </tr>
            '''
            for item in sens:
                html = html +  f'''\
                    <tr>
                        <td style="border: 1px solid black; padding: 3px;">{item.equipment}</td>
                        <td style="border: 1px solid black; padding: 3px;">{item.name}</td>
                        <td style="border: 1px solid black; padding: 3px;">{item.date_next}</td>
                    </tr>
                '''
            html = html + f'''\
                </tbody>
                </table>
                '''  
        if  len(sens) != 0 or len(sens0) != 0 or len(sens2) != 0:
            html = html + f'''\
            <p>Сообщение сгенирировано автоматически, отвечать на него не нужно</p>
            <style>

            </style>
            </body>
            </html>
            '''  
            addr_from = "ASU_service@ntk-corp.ru"                 
            password  = "Hfabr_d_25Ktnybdx`vybdbyJEdfnsq!LF/"   
            recipients = ['malyimv@ntk-corp.ru','LidovskiGA@ntk-corp.ru','ZykovLV@ntk-corp.ru'  ,'MensheninKR@ntk-corp.ru' , 'RasstegaevAS@ntk-corp.ru', 'LozovoiVP@ntk-corp.ru', 'SemizhonovAV@ntk-corp.ru', 'ChuzhaikinSV@ntk-corp.ru']                       
            msg = MIMEMultipart()                              
            msg['From']    = addr_from          
            msg['To']      = ", ".join(recipients)                         
            msg['Subject'] = 'Запланированная проверка датчиков'
            msg.attach(MIMEText(html, 'html', 'utf-8'))   
            print(html) 
            server = smtplib.SMTP('dtu-mail1.suek.ru', 25)                                       
            server.login('suekcorp\ASU_service@suek.ru', password)                   
            server.send_message(msg)                            
            server.quit()

#Timer()              

from reminder.reminder import start_timer

# Запускаем таймер в отдельном потоке
#timer_thread = threading.Thread(target=start_timer, daemon=True)
#timer_thread.start()



def Stat(request): 
    if not request.user.is_authenticated:
	    return redirect("../../../userpofile/login")
    if  request.user.userprofile.department.name == 'IT':
        return redirect("../../../tasks") 
    kips_spisok = []
    current_month_number = datetime.date.today().month
    current_year_number = datetime.date.today().year
    kips = Kip.objects.all()
    for item in kips:
        quantity = 0
        single = {}
        history = History.objects.filter(date__month = current_month_number, date__year = current_year_number, kip = item )
        for hist in history:
            quantity = quantity + hist.quantity
        single['kip'] = item.name  
        single['quantity'] = quantity 
        kips_spisok.append(single)

    if 'year' in request.GET:
        kips_spisok = []
        
        kips = Kip.objects.all()
        for item in kips:
            quantity = 0
            single = {}
            history = History.objects.filter(date__month = request.GET['month'], date__year = request.GET['year'], kip = item )
            for hist in history:
                quantity = quantity + hist.quantity
            single['kip'] = item.name  
            single['quantity'] = quantity 
            kips_spisok.append(single)
    

     
    return render(request, 'stat.html',{'kip':kips_spisok})
# Create your views here.



#A2u4eTxK
def save_pdf(category_sensors, spisok_copy, today, chek, select2):
    pdf = FPDF()
    pdf.add_page()
    font_path = os.path.join(settings.MEDIA_ROOT, 'signatur_sensors', 'fonts', 'DejaVuSansCondensed.ttf')
    pdf.add_font("dejavu", "", font_path, uni=True)
    datet = today.strftime("%d.%m.%Y")
    pdf.set_font("dejavu", size=8)
    pdf.cell(10, txt="п.Ванино",  align="C")
    pdf.cell(181, txt="Угольный терминал", align="R")
    pdf.ln(3)
    pdf.cell(12, txt=datet,  align="C", )
    pdf.cell(177, txt="'Дальтрансуголь'", align="R")
    pdf.ln(15)
    pdf.set_font("dejavu", size=9)
    pdf.cell(193, txt="АКТ  О ПРОВЕДЕНИИ ПРОВЕРКИ РАБОТОСПОСОБНОСТИ ДАТЧИКОВ " + category_sensors.big_name,  align="C", ln=1)
    pdf.ln(15)

    TABLE_DATA = [
        ["Наименование оборудования",'Датчик', "Примечание"]
    ]
    i = 1
    while i <= len(spisok_copy)//2 :
        i_str = str(i)
        if spisok_copy['prim' + i_str] !='':
            slovar = []
            senso = Sensor.objects.get(pk = spisok_copy['idd' + i_str])
            slovar.append(category_sensors.name)
            slovar.append(senso.name)
            slovar.append(spisok_copy['prim' + i_str])
            TABLE_DATA.append(slovar)
        i = i + 1 
    with pdf.table(first_row_as_headings=False) as table:
        for data_row in TABLE_DATA:
            row = table.row()
            for datum in data_row:
                row.cell(datum)
   
    pdf.ln(15)
    pdf.cell(193, txt= 'Инженер КИПиА ' + spisok_copy['select1'])
    pdf.ln(-5)   
    if select2 != '':
        pdf.cell(193, txt= 'Инженер КИПиА ' + spisok_copy['select2'])
        pdf.ln(-5)
        pdf.image(settings.MEDIA_ROOT + '\\signatur_sensors\\' + spisok_copy['select2'] + ".jpg", x=60, w=20, h=10)  
   
    shara = r"\\10.73.209.185\Shara\ТО\Акты проверок АСУТП"
    year = '\\' + str(today.year)
    pdf.image(settings.MEDIA_ROOT + '\\signatur_sensors\\' + spisok_copy['select1'] + ".jpg", x=60, w=20, h=10)    
    if not os.path.isdir(shara + year):
        os.mkdir(shara + year)
    if not os.path.isdir(shara + year +'/' + str(today.month)):
        os.mkdir(shara + year +'/' + str(today.month))
    if not os.path.isdir(shara + year +'/' + str(today.month) + '/' + str(today.day)):
        os.mkdir(shara + year +'/' + str(today.month) + '/' + str(today.day))  
    random_number = random.randint(0, 25)     
    pdf.output(shara + year +'/' + str(today.month) + '/' + str(today.day)+ "/" +  category_sensors.name + str(random_number) + ".pdf")

def process_sensors(request, category_sensors):
    """
    Processes sensor data based on the user's request and category of sensors.
    Args:
        request (HttpRequest): The HTTP request object containing user data and GET/POST parameters.
        category_sensors (CategorySensors): The category of sensors to be processed.
    Returns:
        HttpResponse: Redirects to login page if user is not authenticated.
                      Redirects to tasks page if user belongs to IT department.
                      Renders the 'index.html' template with sensor data and equipment lists.
    The function performs the following operations:
    - Checks if the user is authenticated and belongs to the IT department.
    - Filters and orders sensor data based on GET parameters.
    - Identifies sensors with upcoming, current, and missed dates.
    - Handles POST requests to update sensor data and save history records.
    - Generates a PDF report if sensor data is updated.
    """
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")
    if request.user.userprofile.department.name == 'IT':
        return redirect("../../../tasks")
    username = request.user.username
    u = User.objects.get(username=username)
    sensor = Sensor.objects.filter(equipment=category_sensors).order_by('order')
    if 'prosh_date_searh' in request.GET and request.GET['prosh_date_searh'] != 0:
        if request.GET['prosh_date_searh'] == '1':
            sensor = Sensor.objects.filter(equipment=category_sensors).order_by('-date')
        else:
            sensor = Sensor.objects.filter(equipment=category_sensors).order_by('date')
    
    if 'next_date_searh' in request.GET and request.GET['next_date_searh'] != 0:
        if request.GET['next_date_searh'] == '1':
            sensor = Sensor.objects.filter(equipment=category_sensors).order_by('-date_next')
        else:
            sensor = Sensor.objects.filter(equipment=category_sensors).order_by('date_next')
    
    if 'fio_alfavit_search' in request.GET and request.GET['fio_alfavit_search'] != 0:
        if request.GET['fio_alfavit_search'] == '1':
            sensor = Sensor.objects.filter(equipment=category_sensors).order_by('user')
    
    category_sensors_time = category_sensors.time
    today = datetime.date.today()
    two_days = Sensor.objects.filter(date_next=today + datetime.timedelta(days=3))
    one_days = Sensor.objects.filter(date_next=today + datetime.timedelta(days=1))
    todayy = Sensor.objects.filter(date_next=today)
    missed = Sensor.objects.filter(date_next__lt=today)
    sps = []
    sps_missed = []
    for item in two_days.values():
        if not item in sps:
            sps.append(item)
    for item in one_days.values():
        if not item in sps:
            sps.append(item)
    for item in todayy.values():
        if not item in sps:
            sps.append(item)
    for item in missed.values():
        if not item in sps_missed:
            sps_missed.append(item)
    
    if request.method == 'POST':
        today = datetime.date.today()
        spisok = request.POST
        spisok_copy = spisok.copy()
        select2 = ''
        del spisok_copy['csrfmiddlewaretoken']
        if  len(spisok_copy['select2']) != 0:
            select2 = spisok_copy['select2']
        del spisok_copy['select2']    
        i = 1
        chek = 0
        if spisok_copy['select1'] != '':
            while i <= len(spisok_copy) // 2:
                i_str = str(i)
                if spisok_copy['prim' + i_str] != '':
                    senso = Sensor.objects.get(pk=spisok_copy['idd' + i_str])
                    senso.date = today
                    senso.comm = spisok_copy['prim' + i_str]
                    senso.user = spisok_copy['select1']
                    senso.date_next = today + datetime.timedelta(days=senso.before_date)
                    senso.save()
                    chek = chek + 1
                i = i + 1
            kip = Kip.objects.get(name=spisok_copy['select1'])
            new_history = History(kip=kip, quantity=chek)
            new_history.save()
            if  select2 != '':
                kip2 = Kip.objects.get(name=spisok_copy['select2'])
                new_history2 = History(kip=kip2, quantity=chek)
                new_history2.save()
            if chek > 0:
                save_pdf(category_sensors, spisok_copy, today, chek, select2)
                return redirect(request.path)
    
    return render(request, 'index.html', {'category': category_sensors, 'sensor': sensor, 'equi': sps, 'equi_missed': sps_missed, 'yourname': u})



def Periodicity(request):
   
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")
    if request.user.userprofile.department.name == 'IT':
        return redirect("../../../tasks")
    
    sensor = Sensor.objects.all().order_by('name')
    
    
    username = request.user.username
    u = User.objects.get(username=username)
    today = datetime.date.today()
    two_days = Sensor.objects.filter(date_next=today + datetime.timedelta(days=3))
    one_days = Sensor.objects.filter(date_next=today + datetime.timedelta(days=1))
    todayy = Sensor.objects.filter(date_next=today)
    missed = Sensor.objects.filter(date_next__lt=today)
    sps = []
    sps_missed = []
    for item in two_days.values():
        if not item in sps:
            sps.append(item)
    for item in one_days.values():
        if not item in sps:
            sps.append(item)
    for item in todayy.values():
        if not item in sps:
            sps.append(item)
    for item in missed.values():
        if not item in sps_missed:
            sps_missed.append(item)
    
    if request.method == 'POST':
        today = datetime.date.today()
        spisok = request.POST
        spisok_copy = spisok.copy()
        
        del spisok_copy['csrfmiddlewaretoken']
        
        i = 1
        chek = 0
        
        while i <= len(spisok_copy) // 2:

            i_str = str(i)
            if spisok_copy['prim' + i_str] != '':
                
                senso = Sensor.objects.get(pk=spisok_copy['idd' + i_str])
                
                senso.before_date = spisok_copy['prim' + i_str]
                
                senso.date_next = senso.date + datetime.timedelta(days=int(senso.before_date))
                senso.save()
                chek = chek + 1
            i = i + 1
        return redirect(request.path)    
            
            
    
    return render(request, 'periodicity.html', { 'sensor': sensor, 'equi': sps, 'equi_missed': sps_missed, 'yourname': u})

def Sensors(request):
    
    category_sensors = Equipment.objects.get(pk=1)
    return process_sensors(request, category_sensors)

def Vo(request):
    category_sensors = Equipment.objects.get(pk=2)
    return process_sensors(request, category_sensors)

def S_ch(request):
    category_sensors = Equipment.objects.get(pk=12)
    return process_sensors(request, category_sensors)

def Sr1(request):
    category_sensors = Equipment.objects.get(pk=4)
    return process_sensors(request, category_sensors)

def Sr2(request):
    category_sensors = Equipment.objects.get(pk=5)
    return process_sensors(request, category_sensors)

def Sr3(request):
    category_sensors = Equipment.objects.get(pk=8)
    return process_sensors(request, category_sensors)

def Sr4(request):
    category_sensors = Equipment.objects.get(pk=6)
    return process_sensors(request, category_sensors)

def Sp1(request):
    category_sensors = Equipment.objects.get(pk=7)
    return process_sensors(request, category_sensors)

def Sp2(request):
    category_sensors = Equipment.objects.get(pk=9)
    return process_sensors(request, category_sensors)

def Smrk1(request):
    category_sensors = Equipment.objects.get(pk=10)
    return process_sensors(request, category_sensors)

def Smrk2(request):
    category_sensors = Equipment.objects.get(pk=11)
    return process_sensors(request, category_sensors)

def Conveer(request):
    category_sensors = Equipment.objects.get(pk=3)
    return process_sensors(request, category_sensors)

def Vo1(request):
    category_sensors = Equipment.objects.get(pk=15)
    return process_sensors(request, category_sensors)

def Vo2(request):
    category_sensors = Equipment.objects.get(pk=16)
    return process_sensors(request, category_sensors)