from django.contrib import admin
from .models import Debt, Notification, Repayment

# Register your models here.
admin.site.register([Debt, Repayment, Notification])