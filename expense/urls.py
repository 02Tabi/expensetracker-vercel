from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='home'),

    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard-data/', views.dashboard_data, name='dashboard_data'),

    path('expenses/', views.expenses, name='expenses'),
    path('add-expense/', views.add_expense, name='add_expense'),
    path('edit-expense/<int:expense_id>/', views.edit_expense, name='edit_expense'),
    path('delete-expense/<int:expense_id>/', views.delete_expense, name='delete_expense'),

    path('income/', views.income, name='income'),
    path('add-income/', views.add_income, name='add_income'),

    path('budget/', views.budget, name='budget'),
    path('budget-check/', views.budget_check, name='budget_check'),
    path('inventory/', views.inventory, name='inventory'),
    path('contacts/', views.contacts, name='contacts'),
    path('contacts-data/', views.contacts_data, name='contacts_data'),

    path('notifications/', views.notifications, name='notifications'),
    path('notifications-data/', views.notifications_data, name='notifications_data'),
    path('notification-read/<int:notification_id>/', views.mark_notification_read, name='mark_notification_read'),

    path('settings/', views.settings_page, name='settings'),
    path('profile/', views.profile_view, name='profile'),

    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
] 
