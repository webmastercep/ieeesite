from django.urls import path
from . import views

urlpatterns = [
    path('',views.home,name="home"),
    path('events',views.events,name="events"),
    path('construction',views.warn,name="warning page"),
    path('events/<str:ev_id>',views.eventdetails,name="events"),
    path('blog',views.blog,name="blog"),
    path('blog/<str:bl_id>',views.showblog,name="events"),
    path('execom',views.execom,name="execom"),
]