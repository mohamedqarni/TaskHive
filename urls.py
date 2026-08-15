from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('tasks/create/', views.create_task, name='create_task'),
    path('tasks/<int:task_id>/', views.task_detail, name='task_detail'),
    path(
    'tasks/<int:task_id>/bid/',
    views.create_bid,
    name='create_bid'
),

   path(
    'tasks/<int:task_id>/bids/',
    views.task_bids,
    name='task_bids'
),

  path(
    'bids/<int:bid_id>/choose/',
    views.choose_winner,
    name='choose_winner'
), 
  path(
    'my-tasks/',
    views.my_tasks,
    name='my_tasks'
),
  path(
    'my-bids/',
    views.my_bids,
    name='my_bids'
),
]