from django.urls import path
from . import views

urlpatterns=[
    path('', views.blog_list, name='blog_list'),
    path('register/', views.register_user, name='register'),
    path('login/', views.login_user, name='login'),
    path('add-blog/', views.add_blog, name='add_blog'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('mod/user/<int:id>/delete/', views.admin_delete_user, name='admin_delete_user'),
    path('mod/blog/<int:id>/', views.admin_view_blog, name='admin_view_blog'),
    path('mod/blog/<int:id>/delete/', views.admin_delete_blog, name='admin_delete_blog'),
    path('mod/comment/<int:id>/delete/', views.admin_delete_comment, name='admin_delete_comment'),
    path('profile/', views.profile, name='profile'),
    path('blog/<int:id>/', views.blog_detail, name='blog_detail'),
    path('blog/<int:id>/edit/', views.edit_blog, name='edit_blog'),
    path('blog/<int:id>/delete/', views.delete_blog, name='delete_blog'),
    path('blog/<int:id>/comment/', views.add_comment, name='add_comment'),
]