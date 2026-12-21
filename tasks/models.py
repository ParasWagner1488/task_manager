from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Task(models.Model):
    owner = models.ForeignKey(User,on_delete=models.CASCADE)
    title = models.CharField('Название',max_length=200)
    date_added = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    description = models.TextField('Описание',blank=True)
    due_date = models.DateTimeField('Срок (Москва)',null=True,blank=True)
    priority = models.CharField('Приоритет',max_length=8,choices=[('low','Низкий'),('normal','Обычный'),('high','Высокий')],default='normal')
    completed = models.BooleanField('Выполнена',default=False)

    @property
    def overdue(self):
        return not self.completed and self.due_date and self.due_date < timezone.now()

    class Meta:
        ordering = ['completed',models.Case(models.When(priority='high',then=0),models.When(priority='normal',then=1),default=2),models.F('due_date').asc(nulls_last=True),'-pk']
