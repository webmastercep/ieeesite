from django.contrib import admin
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

admin.site.register(Poster)
admin.site.register(Photo)
admin.site.register(Event)
admin.site.register(Blog)
admin.site.register(GeneralBody)
admin.site.register(ComSoc)
admin.site.register(WIE)
admin.site.register(CS)
admin.site.register(SPS)
admin.site.register(SIGHT)
admin.site.register(TechTeam)
admin.site.register(ContentTeam)
admin.site.register(PublicityTeam)
admin.site.register(DesignTeam)
