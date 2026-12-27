from django.conf import settings
from django.urls import resolve

import core


def page_context(request) -> dict:
    from .models import Page

    lookups = {}
    match = resolve(request.path)
    view = match.url_name
    if app := match.namespace:
        if app in settings.EXCLUDE_FROM_PAGE:
            return {}
        lookups["app"] = app
    lookups["view"] = view
    if params := match.kwargs:
        lookups["params"] = list(params.values())

    try:
        page = Page.objects.get(**lookups)
    except core.models.Page.DoesNotExist:
        return {}
    context = {"title": page.title, "subtitle": page.subtitle, "blurb": page.blurb, "body": page.body}
    return context


def nav_links(request):
    from .models import NavLink

    links = NavLink.objects.all().order_by("root_pos")
    nav = {}
    for link in links:
        if link.root_pos == 0 or not link.root_pos:
            continue
        nav[link] = []
        for page in link.pages.all():
            nav[link].append(page)
    context = {"nav": nav}
    return context
