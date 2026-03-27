from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('add-route/', views.add_route, name='add_route'),
    path('find-nth-node/', views.find_nth_node, name='find_nth_node'),
    path('find-longest-node/', views.find_longest_node, name='find_longest_node'),
    path('find-shortest-route/', views.find_shortest_route, name='find_shortest_route'),
]
