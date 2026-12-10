from django.db import models
from django.contrib.auth.models import User
# Create your models here.


class Department(models.Model):
    name = models.CharField(max_length=50)

class Objects(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)

class Task(models.Model):
    id = models.AutoField(primary_key=True)
    local_id = models.PositiveIntegerField(null=True, blank=True)  # Локальный номер задачи
    department = models.ForeignKey(Department, on_delete=models.CASCADE, null=True, blank=True)
    status = models.CharField(max_length=20, default='В работе')
    date_create = models.DateField(auto_now_add= True)
    initiator = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True , related_name= 'initiator_task')
    otdels = models.CharField(max_length=200, blank=True, null=True)
    executor = models.ManyToManyField(User, related_name='tasks')  # Связь с User
    responsible = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True , related_name='responsible_task')
    object = models.ForeignKey(Objects, on_delete=models.CASCADE, blank=True, null=True)
    date_next = models.DateField( blank=True, null=True)
    photos = models.CharField(max_length=200, blank=True, null=True, default='1' )
    files = models.CharField(max_length=200, blank=True, null=True ,default='1')
    description_short = models.CharField(max_length=500, blank=True, null=True)
    require_file = models.CharField(max_length=50, blank=True, null=True)
    require_file_real = models.CharField(max_length=50, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    require_approval = models.BooleanField(default=True)
    executor_last_visit = models.DateTimeField(blank=True, null=True)
    reminder_deadline = models.DateField(blank=True, null=True)
    is_priory = models.BooleanField(default=False)
    class Meta:
        unique_together = ('department', 'local_id')  # Уникальность номера в пределах отдела

    def save(self, *args, **kwargs):
        if not self.local_id:
            last_task = Task.objects.filter(department=self.department).order_by('-local_id').first()
            self.local_id = last_task.local_id + 1 if last_task else 1
        super().save(*args, **kwargs)

class Comment(models.Model):
    id = models.AutoField(primary_key=True)
    date_create = models.DateTimeField(auto_now_add= True)
    initiator = models.CharField(max_length=50, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    task = models.ForeignKey(Task, on_delete=models.CASCADE, blank=True, null=True)
    photos = models.CharField(max_length=200, blank=True, null=True)
    view = models.IntegerField(blank=True,null=True) # 1 - comment, 2 - history

class Section_task(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='sections')
    description = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, default='В работе')
    deadline = models.DateField(blank=True, null=True)
