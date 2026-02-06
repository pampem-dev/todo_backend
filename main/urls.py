from django.urls import path
from .views import tasks_views, users_views, category_views, history_views, views

app_name = 'main'

urlpatterns = [
    # Authentication pages
    path('register/', users_views.register_user, name='register_page'),
    path('login/', users_views.login_user, name='login_page'),
    path('users/current/', users_views.get_current_user, name='current_user'),
    path('home/', views.home_page, name='home_page'),
    
    # Task endpoints
    path('get_all_tasks/', tasks_views.get_all_tasks, name='tasks'),
    path('create_task/', tasks_views.create_task, name='task_create'),
    path('update_task/', tasks_views.update_task, name='task_update'),
    path('delete_task/', tasks_views.delete_task, name='task_delete'),
    path('delete_all_tasks/', tasks_views.delete_all_tasks, name='delete_all_tasks'),
    
    # User endpoints
    path('get_all_users/', users_views.get_all_users, name='users'),
    path('get_user_with_tasks/', users_views.get_user_with_tasks, name='user_with_tasks'),
    path('delete_all_users/', users_views.delete_all_users, name='delete_all_users'),
    
    # Category endpoints
    path('get_all_categories/', category_views.get_all_categories, name='categories'),
    path('create_category/', category_views.create_category, name='category_create'),
    path('delete_category/', category_views.delete_category, name='category_delete'),
    path('get_category_with_tasks/', category_views.get_category_with_tasks, name='category_with_tasks'),
    path('delete_all_categories/', category_views.delete_all_categories, name='delete_all_categories'),
    
    # History endpoints
    path('history/', history_views.get_history, name='history'),
    path('history/clear/', history_views.clear_history, name='clear_history'),
    path('history/<str:history_id>/', history_views.delete_history_item, name='delete_history_item'),
    path('history/batch/', history_views.delete_history_batch, name='delete_history_batch'),
]