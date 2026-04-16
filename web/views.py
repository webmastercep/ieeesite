
from django.conf import settings
from django.http import Http404
from django.shortcuts import render
from django.views.static import serve

from .models import Blog, ComSoc, CS, Event, GeneralBody, Photo, Poster, SPS, WIE


def public_media(request, path):
    if not getattr(settings, 'SERVE_MEDIA', False):
        raise Http404('Media serving is disabled.')
    return serve(request, path, document_root=settings.MEDIA_ROOT, show_indexes=False)


def home(request):
    events = Event.objects.all().order_by('-id')[:4]
    posters = Poster.objects.all().order_by('-id')[:5]
    photos = Photo.objects.all().order_by('-id')[:8]
    return render(request, 'index.html', {'events': events, 'posters': posters, 'photos': photos})


def events(request):
    event = Event.objects.all().order_by('-id')
    return render(request, 'events.html', {'events': event})


def eventdetails(request, ev_id):
    event = Event.objects.get(id=ev_id)
    return render(request, 'eventdetail.html', {'event': event})


def blog(request):
    blogs = Blog.objects.all().order_by('-id')
    return render(request, 'blog.html', {'blogs': blogs})


def showblog(request, bl_id):
    blogs = Blog.objects.get(id=bl_id)
    return render(request, 'showblog.html', {'blog': blogs})


def execom(request):
    gb = GeneralBody.objects.all().order_by('order_number')
    comsoc = ComSoc.objects.all().order_by('order_number')
    cs = CS.objects.all().order_by('order_number')
    sps = SPS.objects.all().order_by('order_number')
    wie = WIE.objects.all().order_by('order_number')
    return render(request, 'execom.html', {'gb': gb, 'comsoc': comsoc, 'cs': cs, 'sps': sps, 'wie': wie})


def warn(request):
    return render(request, 'construct.html')
