import os
from django.conf import settings


def _remove_spaces_name_files(folder_path ):

    for filename in os.listdir(folder_path):
        new_name = filename.replace(" ", "")
        os.rename(os.path.join(folder_path, filename), os.path.join(folder_path, new_name))


def upload_file(files, idd) : 
    uploaded_files_list = []

    for uploaded_file in files:
        file_name = uploaded_file.name  # Имя текущего файла
        save_path = os.path.join(settings.MEDIA_ROOT + '\\task_dir\\' + idd, file_name)  # Путь для сохранения
        print(settings.MEDIA_ROOT + '\\task_dir\\' + idd)
        # Сохраняем файл
        with open(save_path, 'wb+') as destination:
            for chunk in uploaded_file.chunks():
                destination.write(chunk)
        # Добавляем имя файла в списки
        uploaded_files_list.append(file_name)
    uploaded_cleaned_list = [item.replace(" ", "") for item in uploaded_files_list]
    upload_string_file = ", ".join(uploaded_cleaned_list)
    _remove_spaces_name_files(settings.MEDIA_ROOT + '\\task_dir\\'+ str(idd)) 
    return upload_string_file   




