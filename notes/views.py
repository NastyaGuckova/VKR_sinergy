from django.shortcuts import render, redirect, get_object_or_404

from .models import *
#from .forms import *
from userprofile.models import UserProfile
from datetime import date, datetime, timedelta
from tasks.upload_file import *
from django.db.models import Q
import json
from cryptography.fernet import Fernet
import io
from PIL import Image
from django.core.files.uploadedfile import InMemoryUploadedFile
from django.http import JsonResponse
from django.core.files.storage import FileSystemStorage
import uuid  
import markdown

def upload_image(request):
    print("Upload request received.")
    if 'image' in request.FILES:
        image = request.FILES['image']
        print(f"Image received: {image.name}")
        # Открываем изображение и уменьшаем его размер
        img = Image.open(image)
        img.thumbnail((800, 800))  # Установите максимальные размеры
        img_io = io.BytesIO()
        img.save(img_io, format='JPEG', quality=85)  # Сохраните с желаемым качеством
        img_file = InMemoryUploadedFile(img_io, None, image.name, 'image/jpeg', img_io.tell(), None)
        fs = FileSystemStorage()
        filename = fs.save(img_file.name, img_file)
        file_url = fs.url(filename)
        print(f"Image saved at: {file_url}")
        return JsonResponse({'url': file_url})
    else:
        print("No image file found in the request.")
    
    return JsonResponse({'error': 'Invalid request'}, status=400)

def Home(request):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")
    username = request.user.username
    u = User.objects.get(username=username)
    
    # Фильтрация заметок
    my_notes = Note.objects.filter(owner=u)
    shared_notes = Note.objects.filter(shared_with=u).exclude(owner=u)
    public_notes = Note.objects.filter(is_public=True).exclude(owner=u).exclude(shared_with=u)
    
    context = {
        'title': 'Notes. Список заметок',
    }
    return render(request, 'home_notes.html', {
        'yourname': u, 
        'context': context, 
        'my_notes': my_notes, 
        'shared_notes': shared_notes, 
        'public_notes': public_notes
    })


def Create_notes(request):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")
    
    username = request.user.username
    u = User.objects.get(username=username)
    department = User.objects.filter(userprofile__department = u.userprofile.department)
    if request.method == 'POST':
        # Загрузка ключа
        with open('notes/secret.key', 'rb') as key_file:
            key = key_file.read()
            print(key)    
            cipher_suite = Fernet(key)  
        encrypted_content = cipher_suite.encrypt(request.POST['context'].encode()).decode() 
        new_note = Note( title = request.POST['name_note'], content = encrypted_content, owner = u)
        new_note.save()
        if 'shared' in request.POST:
            share = request.POST.getlist('shared')
            print(share)
            shared = User.objects.filter(username__in = share)
            new_note.shared_with.add(*shared)  # Звездочка (*) распаковывает список в аргументы    
        if 'public' in request.POST:
            new_note.is_public = True    
        new_note.save()    
        return  redirect('../../notes/note/'+ str(new_note.id) + '/?message=success_create_note')
        
    else:
        
        context = {
        'title': 'Notes. Создание заметки',
    }
    
    return render(request, 'create_notes.html', {'yourname':u, 'context':context, 'department':department })




def Note_detail(request,uuid):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")
    username = request.user.username
    u = User.objects.get(username=username)  
    note = get_object_or_404(Note, id=uuid)
    shared = list(note.shared_with.all())
    with open('notes/secret.key', 'rb') as key_file:
            key = key_file.read()  
            cipher_suite = Fernet(key)
    decrypted_content = cipher_suite.decrypt(note.content.encode()).decode()

    # Преобразование Markdown в HTML
    html_content = markdown.markdown(decrypted_content)   
    
    if request.method == 'POST':
        if 'delite_note' in request.POST:
            note.delete()
            return  redirect('../..'+ '/?message=success_delite_note')
            
    context = {
        'title': 'Notes. ',
    }
    
    return render(request, 'note_detail.html', {'yourname':u, 'context':context, 'note':note , 'content':html_content, 'shared':shared})


def Edit_note(request,uuid):
    if not request.user.is_authenticated:
        return redirect("../../../userpofile/login")
    username = request.user.username
    u = User.objects.get(username=username)  
    note = get_object_or_404(Note, id=uuid)
    department = User.objects.filter(userprofile__department = u.userprofile.department)
    with open('notes/secret.key', 'rb') as key_file:
            key = key_file.read()  
            cipher_suite = Fernet(key)
    decrypted_content = cipher_suite.decrypt(note.content.encode()).decode()
    shared = list(note.shared_with.all())
    
    if request.method == 'POST':
        if str(decrypted_content) == str(request.POST['context']):
            encrypted_content = cipher_suite.encrypt(request.POST['context'].encode()).decode() 
            note.content = encrypted_content
        share = request.POST.getlist('shared')        
        shared = User.objects.filter(username__in = share)
        note.shared_with.add(*shared)  # Звездочка (*) распаковывает список в аргументы       
        note.save()
    context = {
        'title': 'Notes. Редактирование заметки: ',
    }
    
    return render(request, 'edit_note.html', {'yourname':u, 'context':context, 'note':note , 'content':decrypted_content, 'shared':shared, 'department':department })