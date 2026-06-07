from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('constellations/', views.constellations, name='constellations'),
    path('stars/', views.stars, name='stars'),
    path('planets/', views.planets, name='planets'),
    path('moons/', views.moons, name='moons'),
    path('astronomers/', views.astronomers, name='astronomers'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('add-star/', views.add_star_request, name='add_star_request'),
    path('my-requests/', views.my_requests, name='my_requests'),
    path('moderation/', views.moderation_panel, name='moderation_panel'),
    path('moderate/<int:request_id>/', views.moderate_request, name='moderate_request'),
    path('notifications/', views.notifications, name='notifications'),
]