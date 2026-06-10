"""
URL configuration for webAppPatterns project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include

from . import views
from .views import HomePageView, business_view
from webAppPatterns.api_views import iterate_models_api
app_name = 'webAppPatterns'
urlpatterns = [
    path('select-project/', views.select_project_view, name='select_project'),
    path('run-workflow/<int:project_id>/', views.run_workflow_view, name='run_workflow'),
    path('workflow-results/<int:project_id>/', views.workflow_results_view, name='workflow_results'),
    path('api/project-tasks/<int:project_id>/', views.project_tasks_view, name='project_tasks'),
    path('admin/', admin.site.urls),
    path('home/', HomePageView.as_view(), name='home'),
    path('api/iterate_models/', iterate_models_api, name='iterate_models'),
    path('', views.index_view, name='index'),
    path('business/', views.business_view, name='business_view'),
    path('process-business/', views.process_business_request, name='process_business'),
    path('run-business-process/', views.process_business_request, name='run_business_process'),
]
