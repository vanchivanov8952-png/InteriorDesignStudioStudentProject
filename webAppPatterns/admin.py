from django.contrib import admin
from .models import (Client, Designer, Application, Brief, Project, Room, Moodboard,
                     AIGeneration, File, Task, Message, Contract, Payment, DesignProject)
# Register your models here.
@admin.register(Client, Designer, Application,
                Brief, Project, Room, Moodboard,
                AIGeneration, File, Task, Message,
                Contract, Payment, DesignProject)
class CustomModelAdmin(admin.ModelAdmin):
    pass