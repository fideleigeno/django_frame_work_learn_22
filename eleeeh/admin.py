from django.contrib import admin
from .models import Post, Profile, Tag

admin.site.register([Profile, Post, Tag])
