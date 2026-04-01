from django.contrib import admin
from .models import Photo,Poster,Event,Blog,GeneralBody,ComSoc,WIE,CS,SPS

# Register your models here.

admin.site.register(Poster)
admin.site.register(Photo)
admin.site.register(Event)
admin.site.register(Blog)
admin.site.register(GeneralBody)
admin.site.register(ComSoc)
admin.site.register(WIE)
admin.site.register(CS)
admin.site.register(SPS)