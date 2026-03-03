from django.contrib import admin
from .models import Expense, Budget, Notification

admin.site.register(Expense)
admin.site.register(Budget)
admin.site.register(Notification)
