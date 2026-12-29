
from pathlib import Path

from django.conf import settings
from django.http import Http404
from django.shortcuts import get_object_or_404, render
from django.utils._os import safe_join
from django.views.static import serve

from .models import (
    Blog,
    ComSoc,
    ContentTeam,
    CS,
    DesignTeam,
    Event,
    GeneralBody,
    Photo,
    Poster,
    PublicityTeam,
    SIGHT,
    SPS,
    TechTeam,
    WIE,
)


def public_media(request, path):
    if not getattr(settings, 'SERVE_MEDIA', False):
        raise Http404('Media serving is disabled.')
    roots = [Path(settings.MEDIA_ROOT)]
    bundled_media = Path(settings.BASE_DIR) / 'media'
    if bundled_media != roots[0]:
        roots.append(bundled_media)
    for root in roots:
        try:
            candidate = Path(safe_join(str(root), path))
        except Exception:
            raise Http404('Invalid media path.')
        if candidate.is_file():
            return serve(request, path, document_root=root, show_indexes=False)
    raise Http404('Media file not found.')


def home(request):
    events = Event.objects.all().order_by('-id')[:4]
    posters = Poster.objects.all().order_by('-id')[:5]
    photos = Photo.objects.all().order_by('-id')[:8]
    return render(request, 'index.html', {'events': events, 'posters': posters, 'photos': photos})


def events(request):
    event = Event.objects.all().order_by('-id')
    return render(request, 'events.html', {'events': event})


def eventdetails(request, ev_id):
    try:
        event_pk = int(ev_id)
    except (TypeError, ValueError):
        raise Http404('Event not found.')
    event = get_object_or_404(Event, id=event_pk)
    return render(request, 'eventdetail.html', {'event': event})


def blog(request):
    blogs = Blog.objects.all().order_by('-id')
    return render(request, 'blog.html', {'blogs': blogs})


def showblog(request, bl_id):
    try:
        blog_pk = int(bl_id)
    except (TypeError, ValueError):
        raise Http404('Blog post not found.')
    blogs = get_object_or_404(Blog, id=blog_pk)
    return render(request, 'showblog.html', {'blog': blogs})


def execom(request):
    sections = [
        ('GENERAL BODY', GeneralBody.objects.all().order_by('order_number')),
        ('WOMEN IN ENGINEERING', WIE.objects.all().order_by('order_number')),
        ('COMMUNICATIONS SOCIETY', ComSoc.objects.all().order_by('order_number')),
        ('COMPUTER SOCIETY', CS.objects.all().order_by('order_number')),
        ('SIGNAL PROCESSING SOCIETY', SPS.objects.all().order_by('order_number')),
        ('SIGHT TEAM', SIGHT.objects.all().order_by('order_number')),
        ('TECH TEAM', TechTeam.objects.all().order_by('order_number')),
        ('CONTENT TEAM', ContentTeam.objects.all().order_by('order_number')),
        ('PUBLICITY TEAM', PublicityTeam.objects.all().order_by('order_number')),
        ('DESIGN TEAM', DesignTeam.objects.all().order_by('order_number')),
    ]
    return render(request, 'execom.html', {
        'sections': sections,
        'gb': sections[0][1],
        'wie': sections[1][1],
        'comsoc': sections[2][1],
        'cs': sections[3][1],
        'sps': sections[4][1],
    })


def warn(request):
    return render(request, 'construct.html')
