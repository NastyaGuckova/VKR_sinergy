from django.db import models

# Create your models here.

class Equipment(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=50)
    time = models.IntegerField()
    big_name = models.CharField(max_length=50,blank=True, null=True)
    def __str__ (self):
        return self.name

class Sensor(models.Model):
    name = models.CharField(max_length=50)
    comm = models.TextField(blank=True, null=True)
    date = models.DateField(blank=True, null=True )
    user = models.CharField(max_length=50, blank=True, null=True)
    date_next = models.DateField(blank=True, null=True )
    before_date = models.IntegerField(blank=True, null=True)
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE, blank=True, null=True)
    order = models.IntegerField(blank=True, null=True)
    parent_sensor = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='sub_sensors'
    )

    def __str__(self):
        return self.name

    def is_root(self):
        """Проверяет, является ли датчик корневым (не имеет родителя)"""
        return self.parent_sensor is None

    def is_leaf(self):
        """Проверяет, является ли датчик листовым (не имеет поддатчиков)"""
        return not self.sub_sensors.exists()
    class Meta:
        ordering = ['-order']

    def __str__ (self):
        return self.name

class Kip(models.Model):
    name = models.CharField(max_length=50)
    def __str__ (self):
        return self.name

class History(models.Model):
    date = models.DateField(blank=True, null=True, auto_now_add=True )
    quantity = models.IntegerField(blank=True, null=True)
    kip = models.ForeignKey(Kip, on_delete=models.CASCADE, blank=True, null=True)