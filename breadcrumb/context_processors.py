PAGE_NAMES = {
    'userpofile': 'Профиль',
    'tasks': 'Задачи',
    'notes': 'Заметки',
    'storage': 'Склад',
    # добавьте свои страницы
}
EXCLUDE_PAGES = ['note', 'task' , 'edit_note', 'edit']

def breadcrumbs(request):
    
    crumbs = []
    path = request.path
    parts = path.strip('/').split('/')
    url = ''
    for part in parts:
        if part.lower() in EXCLUDE_PAGES:
            continue  # пропускаем эти части
        url += '/' + part
        # Получаем название из словаря или делаем преобразование
        name = PAGE_NAMES.get(part, part.replace('-', ' ').capitalize())
        crumbs.append({'name': name, 'url': url})
    return {'breadcrumbs': crumbs}



