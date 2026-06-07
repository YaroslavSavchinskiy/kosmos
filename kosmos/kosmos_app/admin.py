from django.contrib import admin
from .models import Constellations, Stars, Planets, Moons, Astronomers, Discoveries, Profile

# Register your models here.
admin.site.register(Constellations)
admin.site.register(Stars)
admin.site.register(Planets)
admin.site.register(Moons)
admin.site.register(Astronomers)
admin.site.register(Discoveries)
admin.site.register(Profile)