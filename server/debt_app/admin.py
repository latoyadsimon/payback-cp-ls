from django.contrib import admin
from .models import Debt, Repayment

# Register your models here.
admin.site.register([Debt, Repayment])