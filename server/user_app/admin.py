from django.contrib import admin
from .models import AppUser, Block

# Register your models here.
admin.site.register([AppUser, Block])