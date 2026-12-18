
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [

    # Dashboard
    path('', views.home, name='home'),

    # Registration and Login
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    # Profile
    path('profile/', views.profile, name='profile'),

    # Manage Customers
    path(
        'manage-customers/',
        views.manage_customers,
        name='manage_customers'
    ),

    path(
        'delete-customer/<int:id>/',
        views.delete_customer,
        name='delete_customer'
    ),

    # Student Details
    path(
        'student-detail/<int:id>/',
        views.student_detail,
        name='student_detail'
    ),

    # Account Activation
    path(
        'activate/<uidb64>/<token>/',
        views.activate_account,
        name='activate'
    ),

    # Change Password
    path(
        'password-change/',
        auth_views.PasswordChangeView.as_view(
            template_name='password_change.html',
            success_url='/password-change/done/'
        ),
        name='password_change'
    ),

    path(
        'password-change/done/',
        auth_views.PasswordChangeDoneView.as_view(
            template_name='password_change_done.html'
        ),
        name='password_change_done'
    ),

    # Forgot Password
    path(
        'forgot-password/',
        auth_views.PasswordResetView.as_view(
            template_name='forgot_password.html',
            email_template_name='password_reset_email.txt',
            html_email_template_name='password_reset_email.html',
            subject_template_name='password_reset_subject.txt',
            success_url='/forgot-password/done/',
        ),
        name='password_reset'
    ),

    # Email Sent
    path(
        'forgot-password/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='password_reset_done.html'
        ),
        name='password_reset_done'
    ),

    # Reset Password
    path(
        'reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='password_reset_confirm.html',
            success_url='/reset/done/'
        ),
        name='password_reset_confirm'
    ),

    # Password Reset Complete
    path(
        'reset/done/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='password_reset_complete.html'
        ),
        name='password_reset_complete'
    ),

    # Delete Student
    path(
        'delete/<int:id>/',
        views.delete_student,
        name='delete_student'
    ),

    # Edit Student
    path(
        'edit/<int:id>/',
        views.edit_student,
        name='edit_student'
    ),

    # Export CSV
    path(
        'export-csv/',
        views.export_students_csv,
        name='export_students_csv'
    ),

    # Import CSV
    path(
        'import-csv/',
        views.import_students_csv,
        name='import_students_csv'
    ),

]
