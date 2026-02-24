from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django import forms
from .models import Project, Task, Attachment

# --- HOME PAGE VIEW ---
def home(request):
    return render(request, 'tasks/home.html')

# --- PROJECT LIST ---
@login_required
def project_list(request):
    projects = Project.objects.filter(owner=request.user)
    return render(request, 'tasks/project_list.html', {'projects': projects})

# --- PROJECT CREATION ---
class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['name', 'description']

@login_required
def create_project(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            return redirect('project_list')
    else:
        form = ProjectForm()

    return render(request, 'tasks/create_project.html', {'form': form})

# --- TASK CREATION ---
class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'deadline', 'status']

@login_required
def create_task(request, project_id):
    project = get_object_or_404(Project, id=project_id)

    if request.method == 'POST':
        task_form = TaskForm(request.POST)
        file_form = AttachmentForm(request.POST, request.FILES)
        
        if task_form.is_valid() and file_form.is_valid():
            task = task_form.save(commit=False)
            task.project = project
            task.save()

            # Save attachment
            attachment = file_form.save(commit=False)
            attachment.task = task
            attachment.save()

            return redirect('project_list')
    else:
        task_form = TaskForm()
        file_form = AttachmentForm()

    return render(request, 'tasks/create_task.html', {'form': task_form, 'file_form': file_form, 'project': project})
from django import forms
from .models import Attachment

class AttachmentForm(forms.ModelForm):
    class Meta:
        model = Attachment
        fields = ['file']
from datetime import date

@login_required
def dashboard(request):
    projects = Project.objects.filter(owner=request.user)
    dashboard_data = []

    for project in projects:
        tasks = project.task_set.all()
        pending = tasks.filter(status='Pending').count()
        in_progress = tasks.filter(status='In Progress').count()
        completed = tasks.filter(status='Completed').count()
        overdue = tasks.filter(deadline__lt=date.today(), status__in=['Pending', 'In Progress']).count()

        dashboard_data.append({
            'project': project,
            'total_tasks': tasks.count(),
            'pending': pending,
            'in_progress': in_progress,
            'completed': completed,
            'overdue': overdue
        })

    return render(request, 'tasks/dashboard.html', {'dashboard_data': dashboard_data})