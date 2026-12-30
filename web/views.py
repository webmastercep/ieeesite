from pathlib import Path

from django.conf import settings
from django.http import Http404
from django.shortcuts import get_object_or_404, render
from django.utils._os import safe_join
from django.views.static import serve

from . import sanity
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


def _media_url(field) -> str:
    if not field:
        return ''
    try:
        return field.url
    except ValueError:
        return ''


def _serialize_db_event(ev: Event) -> dict:
    return {
        'id': ev.id,
        'name': ev.name,
        'short_des': ev.short_des or '',
        'long_desc': ev.long_desc or '',
        'is_registration_open': ev.is_registration_open,
        'reg_link': ev.reg_link or '',
        'image_url': _media_url(ev.image),
        'alt': ev.name,
    }


def _serialize_db_blog(bl: Blog) -> dict:
    return {
        'id': bl.id,
        'heading': bl.heading,
        'author_name': bl.author_name,
        'author_desig': bl.author_desig,
        'content': bl.content,
        'image_url': _media_url(bl.image),
        'alt': bl.heading,
    }


def _serialize_db_member(m) -> dict:
    pic = _media_url(m.picture)
    return {
        'name': m.name,
        'position': m.position,
        'linkedin_link': m.linkedin_link or '#',
        'picture_url': f'{pic}?v=4' if pic else '',
    }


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
    cms_home = sanity.fetch_home_data() if sanity.is_configured() else None

    if cms_home and (cms_home['posters'] or cms_home['photos'] or cms_home['events']):
        events = cms_home['events']
        posters = cms_home['posters']
        photos = cms_home['photos']
        site_settings = cms_home.get('site') or {}
    else:
        events = [_serialize_db_event(e) for e in Event.objects.all().order_by('-id')[:4]]
        posters = [
            {'image_url': _media_url(p.image), 'alt': ''}
            for p in Poster.objects.all().order_by('-id')[:5]
            if p.image
        ]
        photos = [
            {'image_url': _media_url(p.image), 'alt': ''}
            for p in Photo.objects.all().order_by('-id')[:8]
            if p.image
        ]
        site_settings = (cms_home or {}).get('site') or {}

    return render(
        request,
        'index.html',
        {
            'events': events,
            'posters': posters,
            'photos': photos,
            'site': site_settings,
        },
    )


def events(request):
    cms_events = sanity.fetch_events() if sanity.is_configured() else None
    if cms_events:
        event_list = cms_events
    else:
        event_list = [_serialize_db_event(e) for e in Event.objects.all().order_by('-id')]
    return render(request, 'events.html', {'events': event_list})


def eventdetails(request, ev_id):
    if sanity.is_configured():
        cms_event = sanity.fetch_event_detail(ev_id)
        if cms_event:
            return render(request, 'eventdetail.html', {'event': cms_event})

    try:
        event_pk = int(ev_id)
    except (TypeError, ValueError):
        raise Http404('Event not found.')
    event = get_object_or_404(Event, id=event_pk)
    return render(request, 'eventdetail.html', {'event': _serialize_db_event(event)})


def blog(request):
    cms_blogs = sanity.fetch_blogs() if sanity.is_configured() else None
    if cms_blogs:
        blogs = cms_blogs
    else:
        blogs = [_serialize_db_blog(b) for b in Blog.objects.all().order_by('-id')]
    return render(request, 'blog.html', {'blogs': blogs})


def showblog(request, bl_id):
    if sanity.is_configured():
        cms_blog = sanity.fetch_blog_detail(bl_id)
        if cms_blog:
            return render(request, 'showblog.html', {'blog': cms_blog})

    try:
        blog_pk = int(bl_id)
    except (TypeError, ValueError):
        raise Http404('Blog post not found.')
    post = get_object_or_404(Blog, id=blog_pk)
    return render(request, 'showblog.html', {'blog': _serialize_db_blog(post)})


def execom(request):
    cms_execom = sanity.fetch_execom() if sanity.is_configured() else None
    if cms_execom and cms_execom.get('sections'):
        return render(
            request,
            'execom.html',
            {
                'execom_title': cms_execom['page_title'],
                'execom_subtitle': cms_execom['page_subtitle'],
                'sections': cms_execom['sections'],
            },
        )

    sections = [
        ('GENERAL BODY', [_serialize_db_member(m) for m in GeneralBody.objects.all().order_by('order_number')]),
        ('WOMEN IN ENGINEERING', [_serialize_db_member(m) for m in WIE.objects.all().order_by('order_number')]),
        ('COMMUNICATIONS SOCIETY', [_serialize_db_member(m) for m in ComSoc.objects.all().order_by('order_number')]),
        ('COMPUTER SOCIETY', [_serialize_db_member(m) for m in CS.objects.all().order_by('order_number')]),
        ('SIGNAL PROCESSING SOCIETY', [_serialize_db_member(m) for m in SPS.objects.all().order_by('order_number')]),
        ('SIGHT TEAM', [_serialize_db_member(m) for m in SIGHT.objects.all().order_by('order_number')]),
        ('TECH TEAM', [_serialize_db_member(m) for m in TechTeam.objects.all().order_by('order_number')]),
        ('CONTENT TEAM', [_serialize_db_member(m) for m in ContentTeam.objects.all().order_by('order_number')]),
        ('PUBLICITY TEAM', [_serialize_db_member(m) for m in PublicityTeam.objects.all().order_by('order_number')]),
        ('DESIGN TEAM', [_serialize_db_member(m) for m in DesignTeam.objects.all().order_by('order_number')]),
    ]
    return render(
        request,
        'execom.html',
        {
            'execom_title': (cms_execom or {}).get('page_title') or "EXECOM '26",
            'execom_subtitle': (cms_execom or {}).get('page_subtitle')
            or 'IEEE Student Branch • College of Engineering Poonjar',
            'sections': sections,
            'gb': sections[0][1],
            'wie': sections[1][1],
            'comsoc': sections[2][1],
            'cs': sections[3][1],
            'sps': sections[4][1],
        },
    )


def warn(request):
    return render(request, 'construct.html')
