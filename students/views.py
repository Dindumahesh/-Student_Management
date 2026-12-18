
import csv

from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.contrib import messages
from django.core.validators import validate_email
from django.core.exceptions import ValidationError, PermissionDenied
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode

from django.contrib.auth import (
    authenticate,
    login as auth_login,
    logout,
    get_user_model
)

from django.contrib.auth.decorators import login_required
from django.contrib.auth.tokens import default_token_generator

from .models import Student, UserProfile
from .forms import RegistrationForm


User = get_user_model()


# ==========================================
# REGISTRATION
# ==========================================

def register(request):

    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':

        form = RegistrationForm(request.POST)

        if form.is_valid():

            user = form.save()

            messages.success(
                request,
                "Registration Successful! Your account has been created. Please login."
            )

            return redirect('login')

        messages.error(
            request,
            "Registration failed! Please correct the errors below."
        )

    else:
        form = RegistrationForm()

    return render(
        request,
        'register.html',
        {'form': form}
    )


# ==========================================
# OLD ACCOUNT ACTIVATION LINK SUPPORT
# ==========================================

def activate_account(request, uidb64, token):

    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)

    except (
        TypeError,
        ValueError,
        OverflowError,
        User.DoesNotExist
    ):
        user = None

    if user is not None and default_token_generator.check_token(user, token):

        user.is_active = True
        user.save()

        messages.success(
            request,
            "Account activated successfully! You can now login."
        )

        return redirect('login')

    messages.error(
        request,
        "Activation link is invalid or expired."
    )

    return redirect('login')


# ==========================================
# LOGIN USING EMAIL AND PASSWORD
# ==========================================

def user_login(request):

    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':

        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')

        if not email or not password:
            messages.error(
                request,
                "Please enter email and password."
            )
            return render(request, 'login.html')

        user_obj = User.objects.filter(
            email__iexact=email
        ).first()

        if user_obj is not None:

            user = authenticate(
                request,
                username=user_obj.username,
                password=password
            )

            if user is not None and user.is_active:

                auth_login(request, user)

                messages.success(
                    request,
                    "Login Successful! Welcome."
                )

                return redirect('home')

        messages.error(
            request,
            "Invalid email or password! Please try again."
        )

    return render(request, 'login.html')


# ==========================================
# LOGOUT
# ==========================================

@login_required
def user_logout(request):

    if request.method == 'POST':
        logout(request)

        messages.success(
            request,
            "Logged out successfully!"
        )

        return redirect('login')

    return redirect('home')


# ==========================================
# HOME - DASHBOARD, ADD, SEARCH, FILTER,
# PAGINATION
# ==========================================

@login_required
def home(request):

    user_profile, created = UserProfile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':

        name = request.POST.get('name', '').strip()
        age = request.POST.get('age', '').strip()
        email = request.POST.get('email', '').strip()
        course = request.POST.get('course', '').strip()

        if not all([name, age, email, course]):

            messages.error(
                request,
                "All fields are required!"
            )

        else:

            try:
                age = int(age)

                if age <= 0:

                    messages.error(
                        request,
                        "Age must be greater than 0!"
                    )

                else:

                    validate_email(email)

                    if Student.objects.filter(
                        email__iexact=email
                    ).exists():

                        messages.error(
                            request,
                            "Email already exists!"
                        )

                    else:

                        Student.objects.create(
                            name=name,
                            age=age,
                            email=email,
                            course=course
                        )

                        messages.success(
                            request,
                            "Student added successfully!"
                        )

                        return redirect('home')

            except ValueError:

                messages.error(
                    request,
                    "Please enter a valid age!"
                )

            except ValidationError:

                messages.error(
                    request,
                    "Please enter a valid email address!"
                )

    students = Student.objects.all().order_by('-id')

    search = request.GET.get('search', '')
    course_filter = request.GET.get('course', '')

    if search:
        students = students.filter(name__icontains=search)

    if course_filter:
        students = students.filter(course__iexact=course_filter)

    total_students = Student.objects.count()

    paginator = Paginator(students, 5)

    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'students': page_obj,
        'page_obj': page_obj,
        'total_students': total_students,
        'search': search,
        'course_filter': course_filter,
        'user_profile': user_profile,
    }

    return render(request, 'home.html', context)


# ==========================================
# USER PROFILE - VIEW, EDIT, UPLOAD
# AND REMOVE PHOTO
# ==========================================

@login_required
def profile(request):

    user = request.user

    user_profile, created = UserProfile.objects.get_or_create(
        user=user
    )

    if request.method == 'POST':

        action = request.POST.get('action', '')

        # REMOVE PROFILE PHOTO
        if action == 'remove':

            if user_profile.profile_photo:

                user_profile.profile_photo.delete(save=True)

                messages.success(
                    request,
                    "Profile photo removed successfully!"
                )

            else:

                messages.error(
                    request,
                    "No profile photo to remove!"
                )

            return redirect('profile')

        # UPDATE PERSONAL DETAILS
        elif action == 'update_details':

            username = request.POST.get(
                'username', ''
            ).strip()

            first_name = request.POST.get(
                'first_name', ''
            ).strip()

            last_name = request.POST.get(
                'last_name', ''
            ).strip()

            email = request.POST.get(
                'email', ''
            ).strip().lower()

            if username:

                if User.objects.filter(
                    username__iexact=username
                ).exclude(id=user.id).exists():

                    messages.error(
                        request,
                        "Username already exists!"
                    )

                    return redirect('profile')

                user.username = username

            if email:

                if User.objects.filter(
                    email__iexact=email
                ).exclude(id=user.id).exists():

                    messages.error(
                        request,
                        "Email already registered!"
                    )

                    return redirect('profile')

                try:
                    validate_email(email)

                except ValidationError:

                    messages.error(
                        request,
                        "Please enter a valid email address!"
                    )

                    return redirect('profile')

                user.email = email

            if first_name:
                user.first_name = first_name

            if last_name:
                user.last_name = last_name

            user.save()

            messages.success(
                request,
                "Profile details updated successfully!"
            )

            return redirect('profile')

        # UPLOAD PROFILE PHOTO
        else:

            photo = request.FILES.get('profile_photo')

            if photo:

                if not getattr(photo, 'content_type', '').startswith('image/'):

                    messages.error(
                        request,
                        "Please upload a valid image!"
                    )

                elif photo.size > 5 * 1024 * 1024:

                    messages.error(
                        request,
                        "Image size must be below 5 MB!"
                    )

                else:

                    user_profile.profile_photo = photo
                    user_profile.save()

                    messages.success(
                        request,
                        "Profile photo uploaded successfully!"
                    )

                    return redirect('profile')

            else:

                messages.error(
                    request,
                    "Please select a photo!"
                )

    return render(
        request,
        'profile.html',
        {
            'user': user,
            'user_profile': user_profile
        }
    )


# ==========================================
# VIEW STUDENT DETAILS
# ==========================================

@login_required
def student_detail(request, id):

    student = get_object_or_404(Student, id=id)

    return render(
        request,
        'student_detail.html',
        {'student': student}
    )


# ==========================================
# DELETE STUDENT
# ==========================================

@login_required
def delete_student(request, id):

    student = get_object_or_404(Student, id=id)

    if request.method == 'POST':

        student.delete()

        messages.success(
            request,
            "Student deleted successfully!"
        )

    return redirect('home')


# ==========================================
# EDIT STUDENT
# ==========================================

@login_required
def edit_student(request, id):

    student = get_object_or_404(Student, id=id)

    if request.method == 'POST':

        name = request.POST.get('name', '').strip()
        age = request.POST.get('age', '').strip()
        email = request.POST.get('email', '').strip()
        course = request.POST.get('course', '').strip()

        if not all([name, age, email, course]):

            messages.error(
                request,
                "All fields are required!"
            )

        else:

            try:
                age = int(age)

                if age <= 0:

                    messages.error(
                        request,
                        "Age must be greater than 0!"
                    )

                else:

                    validate_email(email)

                    duplicate_email = Student.objects.filter(
                        email__iexact=email
                    ).exclude(id=student.id).exists()

                    if duplicate_email:

                        messages.error(
                            request,
                            "Email already exists!"
                        )

                    else:

                        student.name = name
                        student.age = age
                        student.email = email
                        student.course = course

                        student.save()

                        messages.success(
                            request,
                            "Student updated successfully!"
                        )

                        return redirect('home')

            except ValueError:

                messages.error(
                    request,
                    "Please enter a valid age!"
                )

            except ValidationError:

                messages.error(
                    request,
                    "Please enter a valid email address!"
                )

    return render(
        request,
        'edit.html',
        {'student': student}
    )


# ==========================================
# EXPORT CSV
# ==========================================

@login_required
def export_students_csv(request):

    response = HttpResponse(content_type='text/csv')

    response['Content-Disposition'] = (
        'attachment; filename="students.csv"'
    )

    writer = csv.writer(response)

    writer.writerow([
        'Name',
        'Age',
        'Email',
        'Course'
    ])

    students = Student.objects.all()

    for student in students:

        writer.writerow([
            student.name,
            student.age,
            student.email,
            student.course
        ])

    return response


# ==========================================
# IMPORT CSV
# ==========================================

@login_required
def import_students_csv(request):

    if request.method == 'POST' and request.FILES.get('csv_file'):

        csv_file = request.FILES['csv_file']

        try:

            decoded_file = (
                csv_file.read()
                .decode('utf-8-sig')
                .splitlines()
            )

            reader = csv.DictReader(decoded_file)

            imported_count = 0
            skipped_count = 0
            seen_emails = set()

            for row in reader:

                name = (row.get('Name') or '').strip()
                age = (row.get('Age') or '').strip()
                email = (row.get('Email') or '').strip()
                course = (row.get('Course') or '').strip()

                if not all([name, age, email, course]):

                    skipped_count += 1
                    continue

                try:

                    age = int(age)

                    if age <= 0:
                        skipped_count += 1
                        continue

                    validate_email(email)

                except (ValueError, ValidationError):

                    skipped_count += 1
                    continue

                email_lower = email.lower()

                if Student.objects.filter(
                    email__iexact=email
                ).exists():

                    skipped_count += 1
                    continue

                if email_lower in seen_emails:

                    skipped_count += 1
                    continue

                Student.objects.create(
                    name=name,
                    age=age,
                    email=email,
                    course=course
                )

                seen_emails.add(email_lower)
                imported_count += 1

            messages.success(
                request,
                f'{imported_count} students imported successfully!'
            )

            if skipped_count > 0:

                messages.warning(
                    request,
                    f'{skipped_count} duplicate or invalid records skipped!'
                )

        except (UnicodeDecodeError, csv.Error):

            messages.error(
                request,
                "Invalid CSV file!"
            )

        return redirect('home')

    return redirect('home')


# ==========================================
# ADMIN - MANAGE CUSTOMER ACCOUNTS
# SUPERUSER ONLY
# ==========================================

@login_required
def manage_customers(request):

    if not request.user.is_superuser:
        raise PermissionDenied

    customers = User.objects.filter(
        is_staff=False,
        is_superuser=False
    ).order_by('-id')

    return render(
        request,
        'manage_customers.html',
        {'customers': customers}
    )


# ==========================================
# ADMIN - DELETE CUSTOMER ACCOUNT
# SUPERUSER ONLY
# ==========================================

@login_required
def delete_customer(request, id):

    if not request.user.is_superuser:
        raise PermissionDenied

    customer = get_object_or_404(
        User,
        id=id,
        is_staff=False,
        is_superuser=False
    )

    if request.method == 'POST':

        username = customer.username
        customer.delete()

        messages.success(
            request,
            f'Customer account {username} deleted successfully!'
        )

    return redirect('manage_customers')
