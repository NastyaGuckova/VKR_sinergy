from django.db import models
from django.contrib.auth.models import User
from tasks.models import Department

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='userprofile')
    rights = models.IntegerField(blank=True, null=True)
    department = models.ForeignKey(Department, on_delete=models.CASCADE, blank=True, null=True)
    home_page = models.CharField(blank=True, null=True, max_length=50)
    conflict_vacation = models.IntegerField(blank=True, null=True)
    card_number = models.CharField(max_length=10, blank=True,  null=True )
    department_exctra = models.CharField(max_length=100, blank=True, null=True)

    def __unicode__ (self):
		    return self.user   
	
	
class Vacation(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    date_start = models.DateField()
    date_end = models.DateField()
    status = models.CharField(blank=True, null=True, max_length=50)
    
    def unicode(self):
        return self.user
    
    def str(self):
        return f"{self.user.name} - {self.date_start} to {self.date_end}"

    def get_conflicting_vacations(self):
        # Получаем все отпуска, которые пересекаются с текущими
        overlapping_vacations = Vacation.objects.filter(
            date_start__lte=self.date_end,
            date_end__gte=self.date_start,
            user__group_id=self.user.conflict_vacation  # Проверка на группу
        ).exclude(user=self.user)  # Исключаем текущий отпуск
        return overlapping_vacations

    def get_color(self):
        if self.status == 'Утвержденый':
            return "#00FF00"  # Зеленый цвет
        elif self.status == 'На утверждении':
            return "#fcba03"  # Желтый цвет
        else:
            return None  # Не отображать