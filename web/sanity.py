"""Sanity CMS GROQ client for the IEEE SB CEP Django website.

Uses only Python standard library modules so no extra pip dependencies are needed.
When SANITY_PROJECT_ID is configured, views fetch live content & media from Sanity
with short in-memory caching and automatic fallback to the local Django database.
"""

from __future__ import annotations

import html
import json
import logging
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from django.conf import settings

logger = logging.getLogger(__name__)

_CACHE: dict[str, tuple[float, Any]] = {}


def is_configured() -> bool:
    project_id = getattr(settings, 'SANITY_PROJECT_ID', '') or ''
    return bool(project_id.strip() and project_id.strip() != 'your-project-id')


def clear_cache() -> None:
    _CACHE.clear()


def optimize_image_url(url: str | None, width: int | None = None) -> str:
    if not url:
        return ''
    if 'cdn.sanity.io/' not in url:
        return url
    sep = '&' if '?' in url else '?'
    params = ['auto=format', 'fit=max']
    if width:
        params.append(f'w={int(width)}')
    return f'{url}{sep}{"&".join(params)}'


def _render_spans(block: dict[str, Any]) -> str:
    mark_defs = {
        md.get('_key'): md
        for md in (block.get('markDefs') or [])
        if isinstance(md, dict) and md.get('_key')
    }
    out: list[str] = []
    for child in block.get('children') or []:
        if not isinstance(child, dict):
            continue
        text = html.escape(str(child.get('text') or '')).replace('\n', '<br>')
        for mark in child.get('marks') or []:
            if mark == 'strong':
                text = f'<strong>{text}</strong>'
            elif mark == 'em':
                text = f'<em>{text}</em>'
            elif mark == 'underline':
                text = f'<u>{text}</u>'
            elif mark == 'code':
                text = f'<code>{text}</code>'
            elif mark in mark_defs:
                mdef = mark_defs[mark]
                if mdef.get('_type') == 'link' and mdef.get('href'):
                    href = html.escape(str(mdef['href']), quote=True)
                    text = f'<a href="{href}" target="_blank" rel="noopener noreferrer">{text}</a>'
        out.append(text)
    return ''.join(out)


def portable_text_to_html(blocks: Any, fallback_html: str = '') -> str:
    if not isinstance(blocks, list) or not blocks:
        return fallback_html or ''

    parts: list[str] = []
    open_list: str | None = None

    def close_list() -> None:
        nonlocal open_list
        if open_list:
            parts.append(f'</{open_list}>')
            open_list = None

    for block in blocks:
        if not isinstance(block, dict):
            continue
        if block.get('_type') != 'block':
            continue
        list_item = block.get('listItem')
        content = _render_spans(block)
        if list_item:
            tag = 'ol' if list_item == 'number' else 'ul'
            if open_list != tag:
                close_list()
                parts.append(f'<{tag}>')
                open_list = tag
            parts.append(f'<li>{content}</li>')
            continue

        close_list()
        style = block.get('style') or 'normal'
        if style in ('h1', 'h2', 'h3', 'h4'):
            parts.append(f'<{style}>{content}</{style}>')
        elif style == 'blockquote':
            parts.append(f'<blockquote>{content}</blockquote>')
        else:
            parts.append(f'<p>{content}</p>')

    close_list()
    rendered = '\n'.join(parts).strip()
    return rendered or (fallback_html or '')


def query(groq: str, params: dict[str, Any] | None = None) -> Any:
    if not is_configured():
        return None

    project_id = settings.SANITY_PROJECT_ID.strip()
    dataset = (getattr(settings, 'SANITY_DATASET', 'production') or 'production').strip()
    api_version = (getattr(settings, 'SANITY_API_VERSION', '2025-02-19') or '2025-02-19').strip()
    token = (getattr(settings, 'SANITY_API_TOKEN', '') or '').strip()
    use_cdn = bool(getattr(settings, 'SANITY_USE_CDN', True)) and not token
    ttl = int(getattr(settings, 'SANITY_CACHE_TTL', 60))

    cache_key = json.dumps([project_id, dataset, groq, params or {}], sort_keys=True)
    now = time.monotonic()
    if ttl > 0 and cache_key in _CACHE:
        expires_at, cached_val = _CACHE[cache_key]
        if now < expires_at:
            return cached_val

    host = f'{project_id}.apicdn.sanity.io' if use_cdn else f'{project_id}.api.sanity.io'
    qs: dict[str, str] = {'query': groq}
    for key, val in (params or {}).items():
        qs[f'${key}'] = json.dumps(val)

    url = f'https://{host}/v{api_version}/data/query/{urllib.parse.quote(dataset)}?{urllib.parse.urlencode(qs)}'
    req = urllib.request.Request(url, headers={'Accept': 'application/json'})
    if token:
        req.add_header('Authorization', f'Bearer {token}')

    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            payload = json.loads(resp.read().decode('utf-8'))
            result = payload.get('result')
            if ttl > 0:
                _CACHE[cache_key] = (now + ttl, result)
            return result
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        logger.warning('Sanity GROQ query failed: %s', exc)
        return None


def _normalize_event(item: dict[str, Any]) -> dict[str, Any]:
    raw_img = item.get('image_url') or ''
    return {
        'id': item.get('slug') or item.get('_id'),
        'legacy_id': item.get('legacyId'),
        'name': item.get('name') or '',
        'short_des': item.get('short_des') or '',
        'long_desc': portable_text_to_html(item.get('long_desc_blocks'), item.get('legacyHtml') or ''),
        'is_registration_open': bool(item.get('is_registration_open')),
        'reg_link': item.get('reg_link') or '',
        'image_url': optimize_image_url(raw_img, width=1200),
        'alt': item.get('alt') or item.get('name') or '',
    }


def _normalize_blog(item: dict[str, Any]) -> dict[str, Any]:
    raw_img = item.get('image_url') or ''
    return {
        'id': item.get('slug') or item.get('_id'),
        'legacy_id': item.get('legacyId'),
        'heading': item.get('heading') or '',
        'author_name': item.get('author_name') or '',
        'author_desig': item.get('author_desig') or '',
        'content': portable_text_to_html(item.get('content_blocks'), item.get('legacyHtml') or ''),
        'image_url': optimize_image_url(raw_img, width=1200),
        'alt': item.get('alt') or item.get('heading') or '',
    }


def fetch_home_data() -> dict[str, Any] | None:
    groq = """{
      "site": *[_type == "ieeeSiteSettings"][0]{
        siteTitle,
        heroQuote,
        "heroBannerUrl": heroBannerImage.asset->url,
        aboutCollegeHeading,
        aboutCollegeText,
        aboutIeeeHeading,
        aboutIeeeText,
        instagramUrl,
        facebookUrl,
        linkedinUrl,
        youtubeUrl,
        copyrightText
      },
      "posters": *[_type == "ieeePoster" && isActive != false && defined(image.asset)]
        | order(orderRank asc, priority asc, _createdAt desc)[0...10]{
          _id,
          title,
          "image_url": image.asset->url,
          "alt": coalesce(image.alt, title, "")
        },
      "photos": *[_type == "ieeePhoto" && isActive != false && defined(image.asset)]
        | order(orderRank asc, priority asc, _createdAt desc)[0...16]{
          _id,
          caption,
          "image_url": image.asset->url,
          "alt": coalesce(image.alt, caption, "")
        },
      "events": *[_type == "ieeeEvent" && isActive != false]
        | order(featured desc, coalesce(eventDate, _createdAt) desc, legacyId desc)[0...4]{
          _id,
          "slug": slug.current,
          legacyId,
          name,
          "short_des": shortDescription,
          "is_registration_open": coalesce(isRegistrationOpen, false),
          "reg_link": registrationLink,
          "image_url": image.asset->url,
          "alt": coalesce(image.alt, name, "")
        }
    }"""
    data = query(groq)
    if not isinstance(data, dict):
        return None
    posters = [
        {
            'title': p.get('title') or '',
            'image_url': optimize_image_url(p.get('image_url'), width=1200),
            'alt': p.get('alt') or '',
        }
        for p in (data.get('posters') or [])
        if p.get('image_url')
    ]
    photos = [
        {
            'caption': p.get('caption') or '',
            'image_url': optimize_image_url(p.get('image_url'), width=1200),
            'alt': p.get('alt') or '',
        }
        for p in (data.get('photos') or [])
        if p.get('image_url')
    ]
    events = [_normalize_event(e) for e in (data.get('events') or [])]
    site = data.get('site') or {}
    if site.get('heroBannerUrl'):
        site['heroBannerUrl'] = optimize_image_url(site['heroBannerUrl'], width=1920)
    return {
        'site': site,
        'posters': posters,
        'photos': photos,
        'events': events,
    }


def fetch_events() -> list[dict[str, Any]] | None:
    groq = """*[_type == "ieeeEvent" && isActive != false]
      | order(coalesce(eventDate, _createdAt) desc, legacyId desc){
        _id,
        "slug": slug.current,
        legacyId,
        name,
        "short_des": shortDescription,
        "long_desc_blocks": longDescription,
        legacyHtml,
        "is_registration_open": coalesce(isRegistrationOpen, false),
        "reg_link": registrationLink,
        "image_url": image.asset->url,
        "alt": coalesce(image.alt, name, "")
      }"""
    rows = query(groq)
    if not isinstance(rows, list):
        return None
    return [_normalize_event(item) for item in rows]


def fetch_event_detail(identifier: str) -> dict[str, Any] | None:
    groq = """*[_type == "ieeeEvent" && isActive != false && (
        slug.current == $ident || _id == $ident || string(legacyId) == $ident
      )][0]{
        _id,
        "slug": slug.current,
        legacyId,
        name,
        "short_des": shortDescription,
        "long_desc_blocks": longDescription,
        legacyHtml,
        "is_registration_open": coalesce(isRegistrationOpen, false),
        "reg_link": registrationLink,
        "image_url": image.asset->url,
        "alt": coalesce(image.alt, name, "")
      }"""
    item = query(groq, {'ident': str(identifier)})
    if not isinstance(item, dict):
        return None
    return _normalize_event(item)


def fetch_execom() -> dict[str, Any] | None:
    groq = """{
      "settings": *[_type == "ieeeExecomSettings"][0]{
        pageTitle,
        pageSubtitle
      },
      "sections": *[_type == "ieeeExecomSection" && isActive != false]
        | order(orderRank asc, priority asc, title asc){
          _id,
          title,
          priority,
          "members": *[
            _type == "ieeeExecomMember"
            && isActive != false
            && section._ref == ^._id
            && defined(position._ref)
            && position->isActive != false
          ] | order(position->orderRank asc, coalesce(priorityOverride, position->priority, 999) asc, name asc){
            _id,
            name,
            "position": coalesce(customPositionLabel, position->title),
            "priority": coalesce(priorityOverride, position->priority, 999),
            "linkedin_link": coalesce(linkedinUrl, "#"),
            "picture_url": photo.asset->url
          }
        }
    }"""
    data = query(groq)
    if not isinstance(data, dict):
        return None

    sections_out: list[tuple[str, list[dict[str, Any]]]] = []
    for sec in data.get('sections') or []:
        members_out = []
        for m in sec.get('members') or []:
            members_out.append({
                'name': m.get('name') or '',
                'position': m.get('position') or '',
                'linkedin_link': m.get('linkedin_link') or '#',
                'picture_url': optimize_image_url(m.get('picture_url'), width=900),
            })
        if members_out:
            sections_out.append((sec.get('title') or '', members_out))

    settings_doc = data.get('settings') or {}
    return {
        'page_title': settings_doc.get('pageTitle') or "EXECOM '26",
        'page_subtitle': settings_doc.get('pageSubtitle') or 'IEEE Student Branch • College of Engineering Poonjar',
        'sections': sections_out,
    }


def fetch_blogs() -> list[dict[str, Any]] | None:
    groq = """*[_type == "ieeeBlog" && isActive != false]
      | order(coalesce(publishedAt, _createdAt) desc, legacyId desc){
        _id,
        "slug": slug.current,
        legacyId,
        heading,
        "author_name": authorName,
        "author_desig": authorDesignation,
        "content_blocks": content,
        legacyHtml,
        "image_url": image.asset->url,
        "alt": coalesce(image.alt, heading, "")
      }"""
    rows = query(groq)
    if not isinstance(rows, list):
        return None
    return [_normalize_blog(item) for item in rows]


def fetch_blog_detail(identifier: str) -> dict[str, Any] | None:
    groq = """*[_type == "ieeeBlog" && isActive != false && (
        slug.current == $ident || _id == $ident || string(legacyId) == $ident
      )][0]{
        _id,
        "slug": slug.current,
        legacyId,
        heading,
        "author_name": authorName,
        "author_desig": authorDesignation,
        "content_blocks": content,
        legacyHtml,
        "image_url": image.asset->url,
        "alt": coalesce(image.alt, heading, "")
      }"""
    item = query(groq, {'ident': str(identifier)})
    if not isinstance(item, dict):
        return None
    return _normalize_blog(item)
