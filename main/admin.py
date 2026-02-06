from django.contrib import admin
from .models import Task, User, Category

admin.site.register(User)
admin.site.register(Task)
admin.site.register(Category)
