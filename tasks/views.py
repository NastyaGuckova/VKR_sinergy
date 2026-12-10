from django.shortcuts import render, redirect, get_object_or_404

from .models import *
#from .forms import *
from  sensor.models import Sensor
from userprofile.models import UserProfile
from datetime import date, datetime, timedelta
from .upload_file import *
from django.db.models import Q
import json
from .mail import *


def fix():
    dep = Department(name = 'АСУ')
    dep.save()
    depart = Department.objects.get(id = 1)
    
    tasks = Task.objects.all()
    for item in tasks:
        item.department = depart
        item.save()
    print('Готово')


def fix2():
    for department in Task.objects.values_list('department', flat=True).distinct():
        tasks = list(Task.objects.filter(department=department).order_by('id'))
    for index, task in enumerate(tasks, start=1):
        task.local_id = index
    print('Готово')    


def fix3():
    depart = Department.objects.get(id = 1)
    users = User.objects.all()
    
    for user in users:
        userProfile = UserProfile.objects.get(user = user)
        userProfile.department = depart
        userProfile.save()
    print('Готово')    




def Home2(request):
    
        return render(request, 'index1.html', {})

'''
def new_design(request):
    
    pass
        return render(request, 'newdesign_taskHome.html', {'tasks': querysett, 'yourname':u, 'context':context})
'''




def Home(request):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")
    username = request.user.username

    u = User.objects.get(username=username)

    youruser_rights = u.userprofile.rights
    description = request.GET.get('description', None)
    date_start = request.GET.get('date_start', None)  # Начальная дата
    date_end = request.GET.get('date_end', None)      # Конечная дата
    author = request.GET.get('author', None)
    idd = request.GET.get('idd', None)
    status = request.GET.get('status', None)
    obj = request.GET.get('obj', None)
    ispol = request.GET.get('ispol', None)
    # Формирование базового QuerySet
    querysett = Task.objects.exclude(status = 'Завершена' ).filter(department = u.userprofile.department).order_by('-id')

    if 'search_by_creation_date' in request.POST:
        context = {
                'title': 'Tasks. Список задач (поиск по дате создания)',
                
        }
        querysett = Task.objects.exclude(status = 'Завершена' ).filter(department = u.userprofile.department).order_by('-date_create')
        return render(request, 'home.html', {'tasks': querysett, 'yourname':u, 'context':context})

    if 'search_alphabetical' in request.POST:
            context = {
                    'title': 'Tasks. Список задач (поиск по алфавиту)',
                    
            }
            querysett = Task.objects.exclude(status = 'Завершена' ).filter(department = u.userprofile.department).order_by('description_short')
            return render(request, 'home.html', {'tasks': querysett, 'yourname':u, 'context':context})
    if 'search_object' in request.POST:
                context = {
                        'title': 'Tasks. Список задач (поиск по объектам)',
                        
                }
                querysett = Task.objects.exclude(status = 'Завершена' ).filter(department = u.userprofile.department).order_by('object__name')
                return render(request, 'home.html', {'tasks': querysett, 'yourname':u, 'context':context})
    # Применение фильтров (если запрос содержит параметры)
    if description or date or author or idd or status or date_start or date_end:
        queryset = Task.objects.filter(department = u.userprofile.department).order_by('-id')
        if description:
            queryset = queryset.filter(description_short__iregex=description)
        if date_start and date_end:
            queryset = queryset.filter(date_create__range=[date_start, date_end])
        elif date_start:
            queryset = queryset.filter(date_create__gte=date_start)
        elif date_end:
            queryset = queryset.filter(date_create__lte=date_end)
        if author:
            queryset = queryset.filter(initiator__first_name__iregex=author)
        if ispol:
            queryset = queryset.filter(executor__first_name__iregex=ispol)
        if idd: 
            queryset = queryset.filter(local_id=idd)
        if obj:
            queryset = queryset.filter(object__name__icontains=obj)    
        if status:
            queryset = queryset.filter(status__icontains=status)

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
    today = date.today()
    two_days_later = today + timedelta(days=2)
    if Sensor.objects.filter(date_next__lt = two_days_later).exists():

        chek_yellow = '1'
    if Sensor.objects.filter(date_next__lt = today).exists():
        chek_red = '1'

    context = {
        'title': 'Tasks. Список задач',
        'chek_yelow': chek_yellow,
        'chek_red': chek_red
    }
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':  # Проверка на AJAX-запрос
        return render(request, 'searh.html', {'tasks': queryset, 'yourname':u, 'context':context})
    else:
        return render(request, 'home.html', {'tasks': querysett, 'yourname':u, 'context':context})





def Task_create(request):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")

    username = request.user.username
    u = User.objects.get(username=username)
    youruser_rights = u.userprofile.rights
    objects = Objects.objects.all()
    if u.userprofile.rights >1 and u.userprofile.department.name == "IT":
        return redirect('../../tasks' )
        
    user_rights = UserProfile.objects.filter(rights__gte = youruser_rights, department = u.userprofile.department)
    if request.method == 'POST':
        require_file = ''
        if 'doc' in request.POST:
            require_fil = request.POST.getlist('doc')
            print(require_fil)
            require_file = ", ".join(require_fil)
        ini = User.objects.get(username = username)
        print(request.POST)

        if u.userprofile.department.name == "АСУ":
            obj = Objects.objects.filter(pk=request.POST['object']).first()
            if obj is None:
                if request.POST['object_filter'] != '':
                    obj = Objects(name=request.POST['object_filter'])
                    obj.save()
                else:
                    return redirect('../../tasks/task_create' )
                        
            task_new = Task(initiator = ini, department = u.userprofile.department , object = obj ,  description_short = request.POST['short_task'], description = request.POST['big_task'],  require_file = require_file,  )
        else:
            task_new = Task(initiator = ini, department = u.userprofile.department ,  date_next = request.POST['date'], description_short = request.POST['short_task'], description = request.POST['big_task'],  require_file = require_file,  )
        task_new.save()

        if not os.path.exists(settings.MEDIA_ROOT + '\\task_dir\\' + str(task_new.id)):
            os.makedirs(settings.MEDIA_ROOT + '\\task_dir\\' + str(task_new.id))
        images = upload_file(request.FILES.getlist('images'), str(task_new.id))
        files  = upload_file(request.FILES.getlist('doc_upload'), str(task_new.id))
        if images !='':
            task_new.photos = images
        if files != '':
            task_new.files  = files
        if  not 'require_approval' in request.POST:
            task_new.require_approval = False
        if   'is_priory' in request.POST:
            task_new.is_priory = True    
        if 'responsible' in request.POST:
            responsible = User.objects.get(username = request.POST['responsible'])
            task_new.responsible = responsible

        # Собираем все ключи, которые начинаются с "description_section"
        task_section = [key for key in request.POST if key.startswith('descriptionsection')]

        # Проходим по всем группам
        for key in task_section:
            group_number = key.split('_')[-1]  # Получаем номер группы (например, "1")

            # Получаем данные для текущей группы
            description_section = request.POST.get(f'descriptionsection_{group_number}')
            deadline = request.POST.get(f'datesection_{group_number}')


            # Проверяем, что все поля группы заполнены
            if description_section and deadline:
                section_task_new = Section_task(description=description_section,
                                                deadline = deadline,
                                                task = task_new)
                section_task_new.save()

        task_new.save()
        if u.userprofile.department.name != "АСУ":

            exec = request.POST.getlist('executor')
            executors = User.objects.filter(username__in = exec)
        else:
            exec = request.POST.getlist('executor')
            executors = User.objects.filter(userprofile__department_exctra__in = exec)
            task_new.otdels = ", ".join(exec)
            task_new.save()
        task_new.executor.add(*executors)  # Звездочка (*) распаковывает список в аргументы

        # почта
        recipients = []
        if task_new.responsible != None:
            recipients.append(task_new.responsible.email)
        for executor in executors:
            recipients.append(executor.email)
        topic = f'Tasks. Создана новая задача №{task_new.local_id}'
        message = f'''\
            <p> Вы были назначены исполнителем задачи №{task_new.local_id}. Пользовалем {task_new.initiator.first_name} </p>
            <p>{task_new.description} </p>'''
        if task_new.date_next:
            # Опционально: можно отформатировать дату красиво, например: task_new.date_next.strftime('%d.%m.%Y')
                message += f'\n<p>Сроки выполнения до {task_new.date_next}</p>'
    
        message += f"\n <p>Подробнее: <a href='http://10.73.251.43:8888/tasks/task/{str(task_new.id)}'>10.73.251.43:8888/tasks/task/{str(task_new.local_id)}</a></p>"
        
        send_email(message,topic, recipients)
        return redirect('task/'+ str(task_new.id) + '?message=success_create_task')
    

    chek_yellow = ''
    chek_red =  ''
    today = date.today()
    two_days_later = today + timedelta(days=2)
    if Sensor.objects.filter(date_next__lt = two_days_later).exists():

        chek_yellow = '1'
    if Sensor.objects.filter(date_next__lt = today).exists():
        chek_red = '1'
    context = {
        'title': 'Tasks. Создание задачи',
        'chek_yelow': chek_yellow,
        'chek_red': chek_red

    }
    return render(request, 'task_create.html',{'user_rights' : user_rights , 'yourname':u, 'context':context, 'objects':objects})








def Single_task(request,id):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")
    username = request.user.username
    u = User.objects.get(username=username)  
    youruser_rights = u.userprofile.rights
    task = get_object_or_404(Task, id=id)
    if u.userprofile.department != task.department:
        return redirect("../../../tasks")
    section_task = Section_task.objects.filter(task = task)
    print(task.responsible)
    if not task.photos == '1':
        photos = task.photos.split(', ')
    else:
        photos = '1'

    if not task.files == '1':
        files = task.files.split(', ')
    else:
        files= '1'
    if not task.require_file == None :
        require_file = task.require_file.split(', ')
    else:
        require_file = ''

    if not task.require_file_real == None:
        require_file_real = task.require_file_real.split(', ')
    else:
        require_file_real = ''
    #  посещение задачи инициатором
    taskexecutor =list(task.executor.values_list('id', flat=True))
    if u.id in taskexecutor:
        if task.executor_last_visit == None:
            history = Comment(description = 'Первое посещение задачи исполнителем', task = task, view = 2)
            history.save()

        task.executor_last_visit = datetime.now()
        task.save()
    comment = Comment.objects.filter(task = task,view = 1).order_by('-id')
    histor =  Comment.objects.filter(task = task,view = 2).order_by('-id')
    all_section_success = Section_task.objects.filter(task = task).exclude(status="Завершена").count() == 0


    if request.method == 'POST':
        if 'transfer_task' in request.POST:
            history = Comment (description = 'Запрошен перенос срока выполнение задачи исполнителем '
                               + u.first_name+ '. \n' + 'По причине: ' +
                                 request.POST['transfer_task'] , task = task, view = 2)
            history.save()


            # почта
            recipients = [task.initiator.email]
            if task.responsible != None:
                recipients.append(task.responsible.email)
            topic = f'Tasks. Задача №{task.local_id}'

            message = f'''\
                <p> Запрошен перенос срока выполнение задачи № {task.local_id} исполнителем {u.first_name}</p>
                <p> По причине: {request.POST['transfer_task']}</p>
                <p>Тема задачи: { task.description_short}</p>
                    <p>Подробно: { ' '.join( task.description.split()[:40]) if task.description else ''} ...</p>
                <p>Вы можете изменить срок выполнения на странице редактирования: <a href='http://10.73.251.43:8888/tasks/task/{str(task.id)}'>10.73.251.43:8888/tasks/task/{str(task.local_id)}</a></p>
            '''
            send_email(message,topic, recipients)

            return redirect('../../task/'+ str(task.id) + '?message=success_transfer_task')

        if len(request.FILES.getlist('Акт')) != 0  or len(request.FILES.getlist('Фото')) != 0 or len(request.FILES.getlist('Протокол')) != 0 or len(request.FILES.getlist('Видео')) != 0 in  request.FILES:
            if not os.path.exists(settings.MEDIA_ROOT + '\\task_dir\\'+ str(task.id)):
                    os.makedirs(settings.MEDIA_ROOT + '\\task_dir\\'+ str(task.id))
            file_real_name = []
            file_real = []
            for item in request.FILES:
                print(item)
                require_file_real  = upload_file(request.FILES.getlist(item), str(task.id))
                file_real_name.append(item)
                file_real.append(require_file_real)
            save_require_file_real = ", ".join(file_real)
            print(task.require_file)
            base_require_file = []
            if task.require_file is not None:
                base_require_file  = task.require_file.split(', ')
            rezult_new_base_require_file = list(set(base_require_file) - set(file_real_name))
            rezult_new_base_require_file =  ", ".join(rezult_new_base_require_file)
            file_real_name_str = ", ".join(file_real_name)
            task.require_file = rezult_new_base_require_file
            task.require_file_real = save_require_file_real
            task.save()
            history = Comment(description = 'Исполнителем ' + u.first_name +  ' были загружены отчётные документы: ' +
                            file_real_name_str , task = task, view = 2)
            history.save()



        if 'comment' in request.POST:
            new_comment = Comment(description = request.POST['comment'], initiator = u.first_name, task = task, view = 1 )
            new_comment.save()
            #todo
            uploaded_files = request.FILES.getlist('comment_file')  

            if len(uploaded_files) != 0:
                images = upload_file(request.FILES.getlist('comment_file'), str(task.id))
                print(images)
                new_comment.photos = images
            # почта
            
            new_comment.save()
            recipients = [task.initiator.email]
            if task.responsible != None:
                recipients.append(task.responsible.email)
            topic = f'Tasks. Новый комментарий к Задаче №{task.local_id}'
            executors = task.executor.all()
            for executor in executors:
                recipients.append(executor.email)
            if u.email in recipients:
                recipients.remove(u.email)


            message = f'''\
                <p> Новый комментарий к задаче №{task.local_id} от пользователя {u.first_name}</p>
                <p> {new_comment.description} </p>
                <p>Тема задачи: { task.description_short}</p>
                <p>Подробно: { ' '.join( task.description.split()[:40]) if task.description else ''} ...</p>
                <p>Прочитать: <a href='http://10.73.251.43:8888/tasks/task/{str(task.id)}'>10.73.251.43:8888/tasks/task/{str(task.local_id)}</a></p>
            '''
            send_email(message,topic, recipients)

            return redirect('../../task/'+ str(task.id) + '?message=success_comment')

        if 'complete' in request.POST:
            if task.responsible is not None:
                task.status = 'На утверждении отв л'
                task.save()
                history = Comment(description = 'Задача отправлена на утверждение ответственным лицом исполнителем ' + u.first_name , task = task, view = 2)
                history.save()
                recipients = [task.responsible.email]
                topic = f'Tasks. Утверждение задачи №{task.local_id}'

                message = f'''\
                    <p> Задача {task.local_id} по которой Вы являетесь ответственным отправлена на Ваше утверждение </p>
                    <p>Тема задачи: { task.description_short}</p>
                    <p>Подробно: { ' '.join( task.description.split()[:40]) if task.description else ''} ...</p>
                    <p>Прочитать: <a href='http://10.73.251.43:8888/tasks/task/{str(task.id)}'>10.73.251.43:8888/tasks/task/{str(task.local_id)}</a></p>
                '''
                send_email(message,topic, recipients)
                return redirect('../../task/'+ str(task.id) + '?message=success_task_responsible')


            if task.require_approval:
               task.status = 'На утверждении'
               task.save()
               history = Comment(description = 'Задача отправлена на утверждение исполнителем ' + u.first_name , task = task, view = 2)
               history.save()
               # почта

               recipients = [task.initiator.email]
               if task.responsible is not None:
                    recipients.append(task.responsible.email)
               topic = f'Tasks. Утверждение задачи №{task.local_id}'
               executors = task.executor.all()
               for executor in executors:
                   recipients.append(executor.email)
               if u.email in recipients:
                   recipients.remove(u.email)

               message = f'''\
                   <p> Задача {task.local_id} отправлена на утверждение исполнителем  {u.first_name}</p>
                   <p>Тема задачи: { task.description_short}</p>
                   <p>Подробно: { ' '.join( task.description.split()[:40]) if task.description else ''} ...</p>
                   <p>Прочитать: <a href='http://10.73.251.43:8888/tasks/task/{str(task.id)}'>10.73.251.43:8888/tasks/task/{str(task.local_id)}</a></p>
               '''
               send_email(message,topic, recipients)
               return redirect('../../task/'+ str(task.id) + '?message=success_complete')
            else:
               task.status = 'Завершена'
               task.save()
               history = Comment(description = 'Задача завершена исполнителем ' + u.first_name , task = task, view = 2)
               history.save()

                # почта

               recipients = [task.initiator.email]
               if task.responsible != None:
                    recipients.append(task.responsible.email)
               topic = f'Tasks.  Задача №{task.local_id} заврешна'
               executors = task.executor.all()
               for executor in executors:
                   recipients.append(executor.email)
               if u.email in recipients:
                   recipients.remove(u.email)

               message = f'''\
                   <p> Задача {task.local_id} завершена исполнителем  {u.first_name}</p>
                   <p>Тема задачи: { task.description_short}</p>
                    <p>Подробно: { ' '.join( task.description.split()[:40]) if task.description else ''} ...</p>
                   <p>Прочитать: <a href='http://10.73.251.43:8888/tasks/task/{str(task.id)}'>10.73.251.43:8888/tasks/task/{str(task.local_id)}</a></p>
               '''
               send_email(message,topic, recipients)
               return redirect('../../' + '?message=success_task')

        if 'approve_responsible'  in request.POST:
            if task.require_approval == True:
               task.status = 'На утверждении'
               task.save()
               history = Comment(description = 'Задача утверждена ответственным и отправлена на утверждение исполнителем ' + u.first_name , task = task, view = 2)
               history.save()
               # почта

               recipients = [task.initiator.email]
               if task.responsible != None:
                    recipients.append(task.responsible.email)
               topic = f'Tasks. Утверждение задачи №{task.local_id}'
               executors = task.executor.all()
               for executor in executors:
                   recipients.append(executor.email)
               if u.email in recipients:
                   recipients.remove(u.email)

               message = f'''\
                   <p> Задача {task.local_id} отправлена на утверждение исполнителем </p>
                   <p>Тема задачи: { task.description_short}</p>
                    <p>Подробно: { ' '.join( task.description.split()[:40]) if task.description else ''} ...</p>
                   <p>Прочитать: <a href='http://10.73.251.43:8888/tasks/task/{str(task.id)}'>10.73.251.43:8888/tasks/task/{str(task.local_id)}</a></p>
               '''
               send_email(message,topic, recipients)
               return redirect('../../task/'+ str(task.id) + '?message=success_complete')
            else:
               task.status = 'Завершена'
               task.save()
               history = Comment(description = ' Задача утверженаа и завершена  '  , task = task, view = 2)
               history.save()

                # почта

               recipients = [task.initiator.email]
               if task.responsible != None:
                    recipients.append(task.responsible.email)
               topic = f'Tasks.  Задача №{task.local_id} заврешна'
               executors = task.executor.all()
               for executor in executors:
                   recipients.append(executor.email)
               if u.email in recipients:
                   recipients.remove(u.email)

               message = f'''\
                   <p> Задача {task.local_id} завершена исполнителем </p>
                   <p>Тема задачи: { task.description_short}</p>
                <p>Подробно: { ' '.join( task.description.split()[:40]) if task.description else ''} ...</p>
                   <p>Прочитать: <a href='http://10.73.251.43:8888/tasks/task/{str(task.id)}'>10.73.251.43:8888/tasks/task/{str(task.local_id)}</a></p>
               '''
               send_email(message,topic, recipients)
               return redirect('../../' + '?message=success_task')


        if 'approve' in request.POST:
            task.status = 'Завершена'
            task.save()
            history = Comment(description = 'Задача завершена' , task = task, view = 2)
            history.save()
             # почта

            recipients = []
            if task.responsible != None:
                recipients.append(task.responsible.email)
            topic = f'Tasks. Задача №{task.local_id} утверждена и завершена'
            executors = task.executor.all()
            for executor in executors:
                recipients.append(executor.email)
            if u.email in recipients:
                recipients.remove(u.email)

            message = f'''\
                <p> Задача {task.local_id} утвержена пользователем {u.first_name} и завершена</p>
                <p>Тема задачи: { task.description_short}</p>
                    <p>Подробно: { ' '.join( task.description.split()[:40]) if task.description else ''} ...</p>
                <p>Прочитать: <a href='http://10.73.251.43:8888/tasks/task/{str(task.id)}'>10.73.251.43:8888/tasks/task/{str(task.local_id)}</a></p>
            '''
            send_email(message,topic, recipients)
            return redirect('../../' + '?message=success_task_approve')

        if 'close_task' in request.POST:
            task.status = 'Завершена'
            task.save()
            history = Comment(description = 'Задача закрыта пользователем ' + u.first_name , task = task, view = 2)
            history.save()
            return redirect('../../' + '?message=close_task')
        
        if 'refusal_responsible' in request.POST:
            task.status = 'В работе'
            task.save()
            history = Comment(description = 'Задача не утверждена и возвращена исполнителям.\n' + 'По причине:'
                              + request.POST['refusal_responsible'] , task = task, view = 2)
            history.save()

             # почта

            recipients = []
            if task.responsible != None:
                recipients.append(task.responsible.email)
            topic = f'Tasks. Задача №{task.local_id} не утверждена'
            executors = task.executor.all()
            for executor in executors:
                recipients.append(executor.email)
            if u.email in recipients:
                recipients.remove(u.email)

            message = f'''\
                <p> Задача {task.local_id} не утвержена ответственным и возвращена исполнителям </p>
                <p> По причине: {request.POST['refusal_responsible']}  </p>
                <p>Тема задачи: { task.description_short}</p>
                <p>Подробно: { ' '.join( task.description.split()[:40]) if task.description else ''} ...</p>
                <p>Прочитать: <a href='http://10.73.251.43:8888/tasks/task/{str(task.id)}'>10.73.251.43:8888/tasks/task/{str(task.local_id)}</a></p>
            '''
            send_email(message,topic, recipients)
            return redirect('../../task/'+ str(task.id) + '?message=refusal')

        if 'refusal' in request.POST:
            task.status = 'В работе'
            task.save()
            history = Comment(description = 'Задача не утверждена и возвращена исполнителям.\n' + 'По причине:'
                              + request.POST['refusal'] , task = task, view = 2)
            history.save()

             # почта

            recipients = []
            if task.responsible != None:
                recipients.append(task.responsible.email)
            topic = f'Tasks. Задача №{task.local_id} не утверждена'
            executors = task.executor.all()
            for executor in executors:
                recipients.append(executor.email)
            if u.email in recipients:
                recipients.remove(u.email)

            message = f'''\
                <p> Задача {task.local_id} не утвержена и возвращена исполнителям </p>
                <p> По причине: {request.POST['refusal']}  </p>
                <p>Тема задачи: { task.description_short}</p>
                <p>Подробно: { ' '.join( task.description.split()[:40]) if task.description else ''} ...</p>
                <p>Прочитать: <a href='http://10.73.251.43:8888/tasks/task/{str(task.id)}'>10.73.251.43:8888/tasks/task/{str(task.local_id)}</a></p>
            '''
            send_email(message,topic, recipients)
            return redirect('../../task/'+ str(task.id) + '?message=refusal')

        if 'postpone' in request.POST:
            task.status = 'Отложена'
            task.save()
            history = Comment(description = 'Задача отложена пользователем  ' + u.first_name , task = task, view = 2)
            history.save()
            return redirect('../../' + '?message=success_postpone')

        if 'resume' in request.POST:
            task.status = 'В работе'
            task.save()
            history = Comment(description = 'Задача возвращена в работу пользователем  ' + u.first_name , task = task, view = 2)
            history.save()
            return redirect('../../task/'+ str(task.id) + '?message=success_resume')

        if 'new_task' in request.POST:
            task.status = 'В работе'
            
            task.save()
            print('Повторная задача')
            history = Comment(description = 'Повторная задача  ' + u.first_name , task = task, view = 2)
            history.save()
            return redirect('../../' + '?message=')
                
        if 'exit_task' in request.POST:
            task.status = 'Завершена'
            task.save()
            history = Comment(description = 'Задача закрыта пользователем  ' + u.first_name , task = task, view = 2)
            history.save()
            return redirect('../../' + '?message=')
                

        if 'complete_section' in request.POST:
            task_section = Section_task.objects.get(id = request.POST['complete_section'])
            if task.require_approval == True:
                task_section.status = 'На утверждении'
                task_section.save()
                history = Comment(description = 'Раздел задачи отправлен на утверждение пользователем ' + u.first_name , task = task, view = 2)
                history.save()
                recipients = [task.initiator.email]
                if task.responsible != None:
                     recipients.append(task.responsible.email)
                topic = f'Tasks. Утверждение раздела задачи №{task.local_id}'
                executors = task.executor.all()
                for executor in executors:
                    recipients.append(executor.email)
                if u.email in recipients:
                    recipients.remove(u.email)

                message = f'''\
                    <p> Раздел задача {task.local_id} отправлен на утверждение исполнителем  {u.first_name}</p>
                    <p>Тема задачи: { task.description_short}</p>
                    <p>Подробно: { ' '.join( task.description.split()[:40]) if task.description else ''} ...</p>
                    <p>Прочитать: <a href='http://10.73.251.43:8888/tasks/task/{str(task.id)}'>10.73.251.43:8888/tasks/task/{str(task.local_id)}</a></p>
                '''
                send_email(message,topic, recipients)
                return redirect('../../task/'+ str(task.id) + '?message=success_section_complete')
            else:
                task_section.status = 'Завершена'
                task_section.save()
                history = Comment(description = 'Раздел задачи завершён пользователем ' + u.first_name , task = task, view = 2)
                history.save()
                recipients = [task.initiator.email]
                if task.responsible is not None:
                     recipients.append(task.responsible.email)
                topic = f'Tasks. Раздел  задачи №{task.local_id} завершен'
                executors = task.executor.all()
                for executor in executors:
                    recipients.append(executor.email)
                if u.email in recipients:
                    recipients.remove(u.email)

                message = f'''\
                    <p> Задача {task.local_id} завершена исполнителем  {u.first_name}</p>
                    <p>Тема задачи: { task.description_short}</p>
                    <p>Подробно: { ' '.join( task.description.split()[:40]) if task.description else ''} ...</p>
                    <p>Прочитать: <a href='http://10.73.251.43:8888/tasks/task/{str(task.id)}'>10.73.251.43:8888/tasks/task/{str(task.local_id)}</a></p>
                '''
                send_email(message,topic, recipients)
                return redirect('../../task/'+ str(task.id) + '?message=success_section_task')

        if 'approve_section' in request.POST:
            task_section = Section_task.objects.get(id = request.POST['approve_section'])
            task_section.status = 'Завершена'
            task_section.save()
            history = Comment(description = 'Раздел задачи завершён утвержден и завершен  ' , task = task, view = 2)
            history.save()
            recipients = []
            if task.responsible is not None:
                    recipients.append(task.responsible.email)
            topic = f'Tasks. Раздел утвержден задачи №{task.local_id} и завершен'
            executors = task.executor.all()
            for executor in executors:
                recipients.append(executor.email)
            if u.email in recipients:
                recipients.remove(u.email)
            message = f'''\
                <p> Раздел задачи №{task.local_id} утвержден и завершён  </p>
                <p>Тема задачи: { task.description_short}</p>
                <p>Подробно: { ' '.join( task.description.split()[:40]) if task.description else ''} ...</p>
                <p>Прочитать: <a href='http://10.73.251.43:8888/tasks/task/{str(task.id)}'>10.73.251.43:8888/tasks/task/{str(task.local_id)}</a></p>
            '''
            send_email(message,topic, recipients)
            return redirect('../../task/'+ str(task.id) + '?message=success_section_task_approve')

        if 'refusal_section'in request.POST:
            task_section = Section_task.objects.get(id = request.POST['refusal_section_id'])
            task_section.status = 'В работе'
            task_section.save()
            history = Comment(description = 'Раздел задачи не утвержден и возвращен исполнителям.\n' + 'По причине:'
                              + request.POST['refusal_section'] , task = task, view = 2)
            recipients = []
            if task.responsible is not None:
                    recipients.append(task.responsible.email)
            topic = f'Tasks. Раздел не утвержден задачи №{task.local_id} '
            executors = task.executor.all()
            for executor in executors:
                recipients.append(executor.email)
            if u.email in recipients:
                recipients.remove(u.email)
            message = f'''\
                <p> Раздел задачи {task.local_id} не утвержен и возвращенён исполнителям </p>
                <p>Тема задачи: { task.description_short}</p>
                <p>Подробно: { ' '.join( task.description.split()[:40]) if task.description else ''} ...</p>
                <p> По причине: {request.POST['refusal_section']}  </p>
                <p>Прочитать: <a href='http://10.73.251.43:8888/tasks/task/{str(task.id)}'>10.73.251.43:8888/tasks/task/{str(task.local_id)}</a></p>
            '''
            send_email(message,topic, recipients)
            return redirect('../../task/'+ str(task.id) + '?message=success_section_task_refusal')

    chek_yellow = ''
    chek_red =  ''
    today = date.today()
    two_days_later = today + timedelta(days=2)
    if Sensor.objects.filter(date_next__lt = two_days_later).exists():

        chek_yellow = '1'
    if Sensor.objects.filter(date_next__lt = today).exists():
        chek_red = '1'
    context = {
        'title': 'Tasks. Задача',
        'parametr':'№',
        'text':'Последнее посещение задачи исполнителем',
        'chek_yelow': chek_yellow,
        'chek_red': chek_red
    }
    return render(request, 'task_singl.html',{'task': task, 'yourname':u,
                                              'photos':photos, 'files':files,
                                              'comment':comment , 'history':histor,
                                              'media_root': settings.MEDIA_URL, 'require_file':require_file,
                                              'require_file_real':require_file_real,
                                              'rights':youruser_rights,
                                              'sections_task':section_task,
                                              'all_section_success':all_section_success,
                                              'context':context
                                              })




def Edit_task(request, id):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")

    username = request.user.username
    u = User.objects.get(username=username)
    youruser_rights = u.userprofile.rights
    task = get_object_or_404(Task, id=id)
    if u.userprofile.department != task.department:
        return redirect("../../../tasks")
    user_rights = UserProfile.objects.filter(rights__gte = youruser_rights, department = u.userprofile.department )
    cheked_executer = list(task.executor.all())

    if str(task.initiator) != str(username) :
        if youruser_rights > 1:
            return redirect('../../../task/'+ str(task.id) + '?message=error_edit_task')
        if task.status == 'Завершена':
            return redirect('../../../task/'+ str(task.id) + '?message=error_edit_task')

    if not task.photos == '1':
        photos = task.photos.split(', ')
    else:
        photos = '1'

    if not task.files == '1':
        files = task.files.split(', ')
    else:
        files= '1'
    if not task.require_file is None:
        require_file = task.require_file.split(', ')
    else:
        require_file = ''

    if not task.require_file_real is None:
        require_file_real = task.require_file_real.split(', ')
    else:
        require_file_real = ''
    #  посещение задачи инициатором
    taskexecutor =list(task.executor.values_list('id', flat=True))
    if u.id in taskexecutor:
        if task.executor_last_visit == None:
            history = Comment(description = 'Первое посещение задачи исполнителем', task = task, view = 2)
            history.save()

        task.executor_last_visit = datetime.now()
        task.save()
    comment = Comment.objects.filter(task = task,view = 1).order_by('-id')
    histor =  Comment.objects.filter(task = task,view = 2).order_by('-id')



    if request.method == 'POST':
        print(request.POST)
        print(task.executor.all())
        chek = 0
        string_message = 'Задача была изменена пользователем ' + u.first_name + ' \n '
        if str(task.description_short) != str(request.POST['short_task']):
            task.description_short =  request.POST['short_task']
            chek += 1
            string_message = string_message + 'Измененно краткое описание' +'\n '
        old_executer = list(task.executor.values_list('id', flat=True))
        new_executer = request.POST.getlist('executor')
        if set(old_executer) != set(new_executer):
            executors = User.objects.filter(username__in = new_executer)
            print(executors)
            task.executor.set(executors)  # Звездочка (*) распаковывает список в аргументы
            chek += 1
            string_message = string_message + 'Изменены исполнители' +'\n '
        if  str(task.date_next) != str(request.POST['date']):
            task.date_next =  request.POST['date']
            chek += 1
            string_message = string_message + 'Изменены сроки на ' + request.POST['date'] +'\n '
        if  str(task.description) != str(request.POST['big_task']):
            task.description = request.POST['big_task']
            chek += 1
            string_message = string_message + 'Изменено подробное описание' +'\n '
        if  chek != 0:
            task.save()
            comment = Comment(description = string_message, task = task, view = 2)
            comment.save()

            #Почта

            recipients = [task.initiator.email]
            if task.responsible != None:
                recipients.append(task.responsible.email)
            topic = f'Tasks. Изменение Задаче №{task.local_id}'
            executors = task.executor.all()
            for executor in executors:
                recipients.append(executor.email)
            if u.email in recipients:
                recipients.remove(u.email)

            message = f'''\
                <p> Изменение задачи №{task.local_id} </p>
                <p>{string_message}</p>
                <p>Ознакомиться: <a href='http://10.73.251.43:8888/tasks/task/{str(task.id)}'>10.73.251.43:8888/tasks/task/{str(task.local_id)}</a></p>
            '''
            send_email(message,topic, recipients)
        return redirect('../../../task/'+ str(task.id) + '?message=success_edit_task')

    chek_yellow = ''
    chek_red =  ''
    today = date.today()
    two_days_later = today + timedelta(days=2)
    if Sensor.objects.filter(date_next__lt = two_days_later).exists():

        chek_yellow = '1'
    if Sensor.objects.filter(date_next__lt = today).exists():
        chek_red = '1'
    context = {
        'title': 'Tasks. Редактирование задачи',
        'parametr':'№',
        'text':'Последнее посещение задачи исполнителем',
        'chek_yelow': chek_yellow,
        'chek_red': chek_red

    }
    return render(request, 'task_edit.html',{'task': task, 'yourname':u,
                                              'photos':photos, 'files':files,
                                              'comment':comment , 'history':histor,
                                              'media_root': settings.MEDIA_URL, 'require_file':require_file,
                                              'require_file_real':require_file_real,
                                              'user_rights':user_rights,
                                              'rights':cheked_executer,
                                              'context':context})


def Mytask(request):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")

    username = request.user.username
    u = User.objects.get(username=username)
    youruser_rights = u.userprofile.rights
    tasks_activ = Task.objects.filter( executor__username = username, department = u.userprofile.department).exclude(status = 'Завершена').order_by(('-id'))
    #Календарь
    date_ranges = Task.objects.exclude(status = 'Завершена', executor__username = username).order_by(('-id'))
     # Пример нескольких диапазонов с датами, текстами событий и цветами


    date = request.GET.get('date', None)  # Начальная дата
    ispol = request.GET.get('ispol', None)
    # Формирование базового QuerySet
    queryset = Task.objects.exclude(status = 'Завершена' ).order_by('-id')

    # Применение фильтров (если запрос содержит параметры)
    if  date or ispol:
        if date:
            queryset = queryset.filter(date_create__lte=date, date_next__gte = date)
        elif ispol:
            queryset = queryset.filter(executor__username__icontains=ispol)


        queryset = queryset.distinct()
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


    # Создаем словарь для событий по датам
    date_to_events = {}
    for range_ in date_ranges:

        start_date = range_.date_create
        end_date = range_.date_next
        current_date = start_date
        if end_date is not None:
            while current_date <= end_date:
                date_key = current_date.isoformat()
                if date_key not in date_to_events:
                    date_to_events[date_key] = []
                date_to_events[date_key].append({'text': '№ ' + str(range_.id), })
                current_date += timedelta(days=1)
    chek_yellow = ''
    chek_red =  ''
    today = datetime.today()
    two_days_later = today + timedelta(days=2)
    if Sensor.objects.filter(date_next__lt = two_days_later).exists():

        chek_yellow = '1'
    if Sensor.objects.filter(date_next__lt = today).exists():
        chek_red = '1'
    context = {
        'title': 'Tasks. Мои задачи',
        'chek_yelow': chek_yellow,
        'chek_red': chek_red


    }
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':  # Проверка на AJAX-запрос
        return render(request, 'searh.html', {'tasks': queryset, 'yourname':u, 'context':context})
    # Передаем данные в шаблон
    return render(request, 'mytask.html', {
        'date_to_events': json.dumps(date_to_events),'yourname':u,'tasks': tasks_activ, 'context':context  # Передаем словарь как JSON
    })



def Archive(request):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")
    username = request.user.username

    u = User.objects.get(username=username)

    youruser_rights = u.userprofile.rights
    description = request.GET.get('description', None)
    date_start = request.GET.get('date_start', None)  # Начальная дата
    date_end = request.GET.get('date_end', None)      # Конечная дата
    author = request.GET.get('author', None)
    idd = request.GET.get('idd', None)
    status = request.GET.get('status', None)
    ispol = request.GET.get('ispol', None)
    # Формирование базового QuerySet
    querysett = Task.objects.filter(status = 'Завершена' ).filter(department = u.userprofile.department).order_by(('-id'))
    if 'search_by_creation_date' in request.POST:
            context = {
                    'title': 'Tasks. Список задач (поиск по дате создания)',
                    
            }
            querysett = Task.objects.filter(status = 'Завершена' ).filter(department = u.userprofile.department).order_by('-date_create')
            return render(request, 'home.html', {'tasks': querysett, 'yourname':u, 'context':context})
    
    if 'search_alphabetical' in request.POST:
            context = {
                    'title': 'Tasks. Список задач (поиск по алфавиту)',
                    
            }
            querysett = Task.objects.filter(status = 'Завершена' ).filter(department = u.userprofile.department).order_by('description_short')
            return render(request, 'home.html', {'tasks': querysett, 'yourname':u, 'context':context})
    if 'search_object' in request.POST:
                context = {
                        'title': 'Tasks. Список задач (поиск по объектам)',
                        
                }
                querysett = Task.objects.filter(status = 'Завершена' ).filter(department = u.userprofile.department).order_by('object__name')
                return render(request, 'home.html', {'tasks': querysett, 'yourname':u, 'context':context})
    # Применение фильтров (если запрос содержит параметры)
    if description or date or author or idd or status or date_start or date_end:
        queryset = Task.objects.filter(department = u.userprofile.department).order_by(('-id'))
        if description:
            queryset = queryset.filter(description_short__icontains=description)
        if date_start and date_end:
            queryset = queryset.filter(date_create__range=[date_start, date_end])
        elif date_start:
            queryset = queryset.filter(date_create__gte=date_start)
        elif date_end:
            queryset = queryset.filter(date_create__lte=date_end)
        if author:
            queryset = queryset.filter(initiator__first_name__icontains=author)
        if ispol:
            queryset = queryset.filter(executor__first_name__icontains=ispol)
        if idd:
            queryset = queryset.filter(local_id=idd)
        if status:
            queryset = queryset.filter(status__icontains=status)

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
    today = date.today()
    two_days_later = today + timedelta(days=2)
    if Sensor.objects.filter(date_next__lt = two_days_later).exists():

        chek_yellow = '1'
    if Sensor.objects.filter(date_next__lt = today).exists():
        chek_red = '1'
    context = {
        'title': 'Tasks. Архив задач',
        'chek_yelow': chek_yellow,
        'chek_red': chek_red


    }

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':  # Проверка на AJAX-запрос
        return render(request, 'searh.html', {'tasks': queryset, 'yourname':u, 'context':context})
    else:
        return render(request, 'archive.html', {'tasks': querysett, 'yourname':u, 'context':context})



def Responsible(request):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")
    username = request.user.username

    u = User.objects.get(username=username)


    querysett = Task.objects.filter(responsible = u.id ).exclude(status = 'Завершена' ).order_by(('-id'))

    chek_yellow = ''
    chek_red =  ''
    today = date.today()
    two_days_later = today + timedelta(days=2)
    if Sensor.objects.filter(date_next__lt = two_days_later).exists():

        chek_yellow = '1'
    if Sensor.objects.filter(date_next__lt = today).exists():
        chek_red = '1'
    context = {
        'title': 'Tasks. Я ответственный',
        'chek_yelow': chek_yellow,
        'chek_red': chek_red


    }
    return render(request, 'home.html', {'tasks': querysett, 'yourname':u,'context':context})
