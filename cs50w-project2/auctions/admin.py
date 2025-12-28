from django.contrib import admin
from .models import User, List, Category, Bid, Comment

# Register your models here.
admin.site.register(List)
admin.site.register(User)   
admin.site.register(Category)
admin.site.register(Bid)
admin.site.register(Comment)