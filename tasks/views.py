from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .models import Task
from .forms import TaskForm

@login_required
def create(request):
    return editor(request,Task(owner=request.user))

@login_required
def edit(request,pk):
    return editor(request,get_object_or_404(Task,pk=pk,owner=request.user))

def editor(request,obj):
    form = TaskForm(request.POST if request.method=='POST' else None,instance=obj)
    if form.is_valid():
        form.save()
        return redirect('/tasks/')
    heading = 'Редактирование' if obj.pk else 'Новая задача'
    return render(request,'form.html',dict(form=form,heading=heading))

def index(request):
    return render(request,'index.html')

@login_required
def tasks(request):
    return render(request,'tasks.html',{'tasks':Task.objects.filter(owner=request.user)})

@login_required
def delete(request,pk):
    task = get_object_or_404(Task,pk=pk,owner=request.user)
    if request.method == 'POST':
        task.delete()
        return redirect('/tasks/')
    return render(request,'delete.html',{'task':task})

@login_required
@require_POST
def toggle(request,pk):
    task = get_object_or_404(Task,pk=pk,owner=request.user)
    task.completed = not task.completed
    task.save(update_fields=['completed'])
    return redirect('/tasks/')
