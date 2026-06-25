from django.shortcuts import render

# Create your views here.

def commercialization_path(request):
    return render(request, 'app_course_intro/commercialization_path.html')
