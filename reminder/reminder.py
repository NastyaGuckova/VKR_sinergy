import threading
import datetime
import smtplib      
from email.mime.multipart import MIMEMultipart      # Многокомпонентный объект
from email.mime.text import MIMEText
from django.template.loader import render_to_string
from django.conf import settings
from  sensor.models import Sensor  # Импортируем модель Sensor
from tasks.models import Task
from tasks.models import Section_task
from django.db.models import Q 
from django.contrib.sessions.models import Session
from django.contrib.auth import get_user_model
from userprofile.models import User
import time

def send_email(message, topic,recipients):

    html = f'''\
    <html>
    <body>
    '''
    
    html = html + f'''\
    {message}
    <br> <p>Сообщение сгенирировано автоматически, отвечать на него не нужно</p> 
    
    
    </body>
    </html>
    '''  
    addr_from = "ASU_service@ntk-corp.ru"                 
    password  = "Hfabr_d_25Ktnybdx`vybdbyJEdfnsq!LF/"   
    recipientss = recipients                     
    msg = MIMEMultipart()                              
    msg['From']    = addr_from          
    msg['To']      = ", ".join(recipientss)                         
    msg['Subject'] = topic
    msg.attach(MIMEText(html, 'html', 'utf-8'))   
    print(html) 
    server = smtplib.SMTP('dtu-mail1.suek.ru', 25)   
    server.starttls()                                    
    server.login('ASU_service@suek.ru', password)                   
    server.send_message(msg)                            
    server.quit()


def generate_html_content(sensors, title):
    """
    Генерирует HTML-контент для письма на основе списка датчиков и заголовка.
    """
    context = {
        'sensors': sensors,
        'title': title,
    }
    return render_to_string('email_template.html', context)

def check_sensors():
    """
    Проверяет датчики и отправляет уведомление, если есть что-то важное.
    """
    today = datetime.date.today()
    two_days_later = today + datetime.timedelta(days=2)

    # Получаем датчики, которые нужно проверить
    sens2 = Sensor.objects.filter(date_next=two_days_later)  # Через 2 дня
    sens0 = Sensor.objects.filter(date_next=today)  # Сегодня
    sens_past = Sensor.objects.filter(date_next__lt=today)  # Пропущенные

    html_content = ""

    # Добавляем информацию о датчиках, если они есть
    if sens2.exists():
        html_content += generate_html_content(sens2, f"Через 2 дня ({two_days_later}) запланирована проверка датчиков ({sens2.count()} датчиков):")

    if sens0.exists():
        html_content += generate_html_content(sens0, f"Сегодня ({today}) запланирована проверка датчиков. ({sens0.count()} датчиков):")

    if sens_past.exists():
        html_content += generate_html_content(sens_past, f"Пропущена дата проверки датчиков. ({sens_past.count()} датчиков):")

    # Если есть что отправить, отправляем письмо
    if html_content:
        topic = 'Уведомление о проверки датчиков'
        recipients = ['malyimv@ntk-corp.ru','LidovskiGA@ntk-corp.ru','ZykovLV@ntk-corp.ru'  ,'MensheninKR@ntk-corp.ru' , 'RasstegaevAS@ntk-corp.ru', 'LozovoiVP@ntk-corp.ru', 'SemizhonovAV@ntk-corp.ru']
        send_email(html_content,topic, recipients ) 
            
    """
    Проверяет Задачи.
    """
    tasks = Task.objects.filter(reminder_deadline = today).exclude(Q(status="Завершена") 
                                                                  | Q(status="Отложена") 
                                                                  | Q(status="На утверждении")  
                                                                  | Q(status="На утверждении отв л"))
    for task in tasks:
        time.sleep(5)
        recipients = []
        recipients = [task.initiator.email]
        if task.responsible != None:
            recipients.append(task.responsible.email) 
        topic = f'Tasks. Напоминание о задаче №{task.local_id}'
        executors = task.executor.all()
        for executor in executors:
            recipients.append(executor.email)
        message = f'''\
                   <p>Приближается срок сдачи задачи {task.local_id}. Дата сдачи {task.date_next} </p> 
                   <p>Описание задачи: {task.description_short} </p>      
                   <p>Прочитать: <a href='http://10.73.251.43:8888/tasks/task/{str(task.id)}'>10.73.251.43:8888/tasks/task/{str(task.local_id)}</a></p>
               '''
        send_email(message,topic, recipients) 

    tasks0 = Task.objects.filter(date_next = today).exclude(Q(status="Завершена") 
                                                                  | Q(status="Отложена") 
                                                                  | Q(status="На утверждении")  
                                                                  | Q(status="На утверждении отв л"))
    for task in tasks0:
        recipients = []
        recipients = [task.initiator.email]
        if task.responsible != None:
            recipients.append(task.responsible.email) 
        topic = f'Tasks. Напоминание о задаче №{task.local_id}'
        executors = task.executor.all()
        for executor in executors:
            recipients.append(executor.email)
        message = f'''\
                   <p>Сегодня срок сдачи задачи {task.local_id}. </p> 
                   <p style="color:red" >Тема задачи: { task.description_short}</p>
                   <p style="color:red">Подробно: { ' '.join( task.description.split()[:40]) if task.description else ''} ...</p>    
                   <p>Прочитать: <a href='http://10.73.251.43:8888/tasks/task/{str(task.id)}'>10.73.251.43:8888/tasks/task/{str(task.local_id)}</a></p>
               '''
        send_email(message,topic, recipients) 

    tasks_past = Task.objects.filter(date_next__lt=today).exclude(Q(status="Завершена") 
                                                                  | Q(status="Отложена") 
                                                                  | Q(status="На утверждении")  
                                                                  | Q(status="На утверждении отв л"))
    for task in tasks_past:
        recipients = []
        recipients = [task.initiator.email]
        if task.responsible != None:
            recipients.append(task.responsible.email) 
        topic = f'Tasks. Пропущен срок сдачи задачи №{task.local_id}'
        executors = task.executor.all()
        for executor in executors:
            recipients.append(executor.email)
        message = f'''\
                   <p>Пропущен срок сдачи задачи {task.local_id}. </p> 
                   <p style="color:red" >Тема задачи: { task.description_short}</p>
                   <p style="color:red">Подробно: { ' '.join( task.description.split()[:40]) if task.description else ''} ...</p>     
                   <p>Прочитать: <a href='http://10.73.251.43:8888/tasks/task/{str(task.id)}'>10.73.251.43:8888/tasks/task/{str(task.local_id)}</a></p>
               '''
        send_email(message,topic, recipients) 

    section_task2 = Section_task.objects.filter(deadline = two_days_later).exclude(Q(status="Завершена") 
                                                                  | Q(status="Отложена") 
                                                                  | Q(status="На утверждении")  
                                                                  | Q(status="На утверждении отв л"))
    for section in section_task2:
        recipients = []
        recipients = [section.task.initiator.email]
        if task.responsible != None:
            recipients.append(section.task.responsible.email) 
        topic = f'Tasks. Напоминание о разделе задаче №{section.task}'
        executors = task.executor.all()
        for executor in executors:
            recipients.append(executor.email)
        message = f'''\
                   <p>Приближается срок сдачи отдела задачи {section.task}. Дата сдачи {section.deadline} </p> 
                   <p>Описание раздела: {section.description} </p>      
                   <p>Прочитать: <a href='http://10.73.251.43:8888/tasks/task/{str(section.task)}'>10.73.251.43:8888/tasks/task/{str(section.task)}</a></p>
               '''
        send_email(message,topic, recipients) 

    section_task0 = Section_task.objects.filter(deadline = today).exclude(Q(status="Завершена") 
                                                                  | Q(status="Отложена") 
                                                                  | Q(status="На утверждении")  
                                                                  | Q(status="На утверждении отв л"))
    for section in section_task0:
        recipients = []
        recipients = [section.task.initiator.email]
        if task.responsible != None:
            recipients.append(section.task.responsible.email) 
        topic = f'Tasks. Напоминание о разделе задаче №{section.task}'
        executors = task.executor.all()
        for executor in executors:
            recipients.append(executor.email)
        message = f'''\
                   <p>Сегодня срок сдачи отдела задачи {section.task}. Дата сдачи {section.deadline} </p> 
                   <p>Описание раздела: {section.description} </p>      
                   <p>Прочитать: <a href='http://10.73.251.43:8888/tasks/task/{str(section.task)}'>10.73.251.43:8888/tasks/task/{str(section.task)}</a></p>
               '''
        send_email(message,topic, recipients) 

    section_task0 = Section_task.objects.filter(deadline__lt=today).exclude(Q(status="Завершена") 
                                                                  | Q(status="Отложена") 
                                                                  | Q(status="На утверждении")  
                                                                  | Q(status="На утверждении отв л"))
    for section in section_task0:
        recipients = []
        recipients = [section.task.initiator.email]
        if section.task.responsible != None:
            recipients.append(section.task.responsible.email) 
        topic = f'Tasks. Напоминание о разделе задаче №{section.task}'
        executors = task.executor.all()
        for executor in executors:
            recipients.append(executor.email)
        message = f'''\
                   <p>Просрочен срок сдачи отдела задачи {section.task}. Дата сдачи {section.deadline} </p> 
                   <p>Описание раздела: {section.description} </p>      
                   <p>Прочитать: <a href='http://10.73.251.43:8888/tasks/task/{str(section.task)}'>10.73.251.43:8888/tasks/task/{str(section.task)}</a></p>
               '''
        send_email(message,topic, recipients) 

def start_timer():
    while True:
        print("Таймер запущен.")
        now = datetime.datetime.now()

        if now.hour == 8:
            check_sensors()

        if now.hour in [8, 20]:
            users = User.objects.filter(userprofile__rights=3, userprofile__department__name='АСУ').values_list('id', flat=True)
            for session in Session.objects.all():
                data = session.get_decoded()
                if str(data.get('_auth_user_id')) in map(str, users):
                    session.delete()
                    print('сбросил сессии')

        time.sleep(3600)  # Ждём 1 час перед следующим циклом

