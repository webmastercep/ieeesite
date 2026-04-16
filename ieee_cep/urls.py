
from django.contrib import admin
from django.urls import include, path, re_path

from web.views import public_media

urlpatterns = [
    re_path(r'^media/(?P<path>.*)$', public_media),
    path('', include('web.urls')),
    path('admin/', admin.site.urls),
]

admin.site.site_header = "IEEE SB CE POONJAR"
admin.site.site_title = "ADMIN LOGIN"
admin.site.index_title = "ADMIN PANEL"
