from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, logout, login as auth_login
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from django.db.models.functions import ExtractMonth
from django.utils import timezone
import calendar

from .models import Expense, Budget, Notification, Profile


def _create_notification(user, message):
    """Helper to create a notification for a user."""
    Notification.objects.create(user=user, message=message)

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('userpassword')
        user = authenticate(request, username=username, password=password)

        if user:
            auth_login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'auth-login.html')

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        email = request.POST.get('useremail')
        username = request.POST.get('username')
        password = request.POST.get('userpassword')

        if not username or not password:
            messages.error(request, 'Username and password are required.')
            return render(request, 'auth-register.html')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken.')
            return render(request, 'auth-register.html')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered.')
            return render(request, 'auth-register.html')

        user = User.objects.create_user(username=username, email=email, password=password)
        _create_notification(user, f'Welcome to Expense Hub, {username}! Your account was created successfully.')
        messages.success(request, 'Account created successfully! Please login.')
        return redirect('login')

    return render(request, 'auth-register.html')


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    expenses_qs = Expense.objects.filter(user=request.user)

    total_income = expenses_qs.filter(transaction_type='income').aggregate(
        Sum('amount')
    )['amount__sum'] or 0

    total_expenses = expenses_qs.filter(transaction_type='expense').aggregate(
        Sum('amount')
    )['amount__sum'] or 0

    balance = total_income - total_expenses

    now = timezone.now()
    budget = Budget.objects.filter(
        user=request.user,
        month__year=now.year,
        month__month=now.month
    ).first()

    budget_amount = budget.monthly_budget if budget else 0

    unread_count = Notification.objects.filter(user=request.user, is_read=False).count()

    return render(request, "dashboard.html", {
        'total_income': total_income,
        'total_expenses': total_expenses,
        'balance': balance,
        'budget_amount': budget_amount,
        'unread_count': unread_count,
    })

@login_required
def dashboard_data(request):
    expenses_qs = Expense.objects.filter(user=request.user)

    total_income = expenses_qs.filter(transaction_type='income').aggregate(
        Sum('amount')
    )['amount__sum'] or 0

    total_expenses = expenses_qs.filter(transaction_type='expense').aggregate(
        Sum('amount')
    )['amount__sum'] or 0

    balance = total_income - total_expenses

    now = timezone.now()
    budget = Budget.objects.filter(
        user=request.user,
        month__year=now.year,
        month__month=now.month
    ).first()
    budget_amount = float(budget.monthly_budget) if budget else 0

    monthly_data = (
        expenses_qs.filter(transaction_type='expense')
        .annotate(month=ExtractMonth('date'))
        .values('month')
        .annotate(total=Sum('amount'))
        .order_by('month')
    )

    months = [calendar.month_name[e["month"]][:3] for e in monthly_data] or ["No Data"]
    values = [float(e["total"]) for e in monthly_data] or [0]

    recent = list(
        expenses_qs.order_by('-id').values('category', 'amount', 'transaction_type')[:10]
    )

    unread_count = Notification.objects.filter(user=request.user, is_read=False).count()

    return JsonResponse({
        "total_income": float(total_income),
        "total_expenses": float(total_expenses),
        "balance": float(balance),
        "budget": budget_amount,
        "months": months,
        "monthly_sales": values,
        "recent_transactions": recent,
        "unread_notifications": unread_count,
    })


@login_required
def expenses(request):
    expenses = Expense.objects.filter(user=request.user, transaction_type='expense')

    category = request.GET.get("category")
    sort = request.GET.get("sort")
    search = request.GET.get("search")

    if category:
        expenses = expenses.filter(category__icontains=category)

    if search:
        expenses = expenses.filter(description__icontains=search)

    if sort == "amount_asc":
        expenses = expenses.order_by("amount")
    elif sort == "amount_desc":
        expenses = expenses.order_by("-amount")
    elif sort == "date_asc":
        expenses = expenses.order_by("date")
    else:
        expenses = expenses.order_by("-date")

    return render(request, "expenses.html", {"expenses": expenses})

@login_required
def add_expense(request):
    if request.method == "POST":
        category = request.POST.get("category")
        description = request.POST.get("description", "")
        amount = request.POST.get("amount")

        if not category or not amount:
            messages.error(request, "Category and Amount are required.")
            return redirect("add_expense")

        Expense.objects.create(
            user=request.user,
            category=category,
            description=description,
            amount=amount,
            transaction_type='expense'
        )

        _create_notification(request.user, f'New expense added: {category} - ${amount}')

        now = timezone.now()
        budget_obj = Budget.objects.filter(
            user=request.user,
            month__year=now.year,
            month__month=now.month
        ).first()
        if budget_obj:
            total_spent = Expense.objects.filter(
                user=request.user,
                transaction_type='expense',
                date__year=now.year,
                date__month=now.month
            ).aggregate(Sum('amount'))['amount__sum'] or 0
            pct = (total_spent / budget_obj.monthly_budget) * 100 if budget_obj.monthly_budget else 0
            if pct >= 100:
                _create_notification(request.user, f'⚠️ Budget exceeded! You have spent ${total_spent} of ${budget_obj.monthly_budget} budget.')
            elif pct >= 90:
                _create_notification(request.user, f'⚠️ Budget alert: You have used {pct:.0f}% of your monthly budget.')

        messages.success(request, "Expense added successfully!")
        return redirect("expenses")

    return render(request, "add-expense.html")

@login_required
def edit_expense(request, expense_id):
    expense = get_object_or_404(Expense, id=expense_id, user=request.user)

    if request.method == "POST":
        expense.category = request.POST.get("category", expense.category)
        expense.description = request.POST.get("description", expense.description)
        expense.amount = request.POST.get("amount", expense.amount)
        expense.save()

        _create_notification(request.user, f'{expense.transaction_type.title()} updated: {expense.category} - ${expense.amount}')

        messages.success(request, "Record updated successfully!")
        if expense.transaction_type == 'income':
            return redirect("income")
        return redirect("expenses")

    return render(request, "edit-expense.html", {"expense": expense})

@login_required
def delete_expense(request, expense_id):
    expense = get_object_or_404(Expense, id=expense_id, user=request.user)
    transaction_type = expense.transaction_type
    _create_notification(request.user, f'{transaction_type.title()} deleted: {expense.category} - ${expense.amount}')
    expense.delete()
    messages.success(request, "Record deleted successfully.")
    if transaction_type == 'income':
        return redirect("income")
    return redirect("expenses")

@login_required
def income(request):
    incomes = Expense.objects.filter(
        user=request.user,
        transaction_type='income'
    ).order_by('-date')
    return render(request, 'income.html', {'incomes': incomes})

@login_required
def add_income(request):
    if request.method == "POST":
        category = request.POST.get("category", "")
        description = request.POST.get("description", "")
        amount = request.POST.get("amount")

        if not category or not amount:
            messages.error(request, "Source and Amount are required.")
            return redirect("add_income")

        Expense.objects.create(
            user=request.user,
            category=category,
            description=description,
            amount=amount,
            transaction_type='income'
        )

        _create_notification(request.user, f'New income added: {category} - ${amount}')

        messages.success(request, "Income added successfully!")
        return redirect("income")

    return render(request, "add-income.html")

@login_required
def budget(request):
    now = timezone.now()
    budget_obj = Budget.objects.filter(
        user=request.user,
        month__year=now.year,
        month__month=now.month
    ).first()

    if request.method == "POST":
        monthly_budget = request.POST.get("monthly_budget")
        if monthly_budget:
            if budget_obj:
                budget_obj.monthly_budget = monthly_budget
                budget_obj.save()
            else:
                budget_obj = Budget.objects.create(
                    user=request.user,
                    month=now.date().replace(day=1),
                    monthly_budget=monthly_budget
                )
            _create_notification(request.user, f'Budget updated to ${monthly_budget} for {now.strftime("%B %Y")}')
            messages.success(request, "Budget updated successfully!")
            return redirect("budget")

    total_spent = Expense.objects.filter(
        user=request.user,
        transaction_type='expense',
        date__year=now.year,
        date__month=now.month
    ).aggregate(Sum('amount'))['amount__sum'] or 0

    budget_amount = budget_obj.monthly_budget if budget_obj else 0
    remaining = budget_amount - total_spent

    return render(request, 'budget.html', {
        'budget': budget_obj,
        'budget_amount': budget_amount,
        'total_spent': total_spent,
        'remaining': remaining,
    })

@login_required
def inventory(request):
    items = Expense.objects.filter(user=request.user).order_by('-date')
    return render(request, 'inventory.html', {'items': items})

@login_required
def notifications(request):
    notifications_list = Notification.objects.filter(user=request.user).order_by('-timestamp')
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    return render(request, "notifications.html", {"notifications": notifications_list})

@login_required
def notifications_data(request):
    """JSON endpoint for real-time notification updates."""
    notifs = Notification.objects.filter(user=request.user).order_by('-timestamp')[:20]
    unread_count = Notification.objects.filter(user=request.user, is_read=False).count()
    data = []
    for n in notifs:
        data.append({
            'id': n.id,
            'message': n.message,
            'timestamp': n.timestamp.strftime('%Y-%m-%d %H:%M'),
            'is_read': n.is_read,
        })
    return JsonResponse({'notifications': data, 'unread_count': unread_count})

@login_required
def mark_notification_read(request, notification_id):
    """Mark a single notification as read."""
    notif = get_object_or_404(Notification, id=notification_id, user=request.user)
    notif.is_read = True
    notif.save()
    return JsonResponse({'status': 'ok'})

@login_required
def settings_page(request):
    return render(request, "settings.html")

@login_required
def profile_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        user.email = request.POST.get('email', '')
        new_username = request.POST.get('username', user.username)
        if new_username and new_username != user.username:
            if not User.objects.filter(username=new_username).exclude(id=user.id).exists():
                user.username = new_username
            else:
                messages.error(request, 'Username already taken.')
                return redirect('profile')
        user.save()

        profile.bio = request.POST.get('bio', '')
        profile.phone = request.POST.get('phone', '')
        if 'avatar' in request.FILES:
            profile.avatar = request.FILES['avatar']
        profile.save()

        messages.success(request, 'Profile updated successfully!')
        return redirect('profile')

    return render(request, 'profile.html', {'profile': profile})

@login_required
def contacts(request):
    """Show all registered users as contacts (excluding current user)."""
    all_users = User.objects.exclude(id=request.user.id).order_by('username')
    return render(request, 'contacts.html', {'contacts': all_users})

@login_required
def contacts_data(request):
    """JSON endpoint for real-time contacts updates."""
    all_users = User.objects.exclude(id=request.user.id).order_by('username')
    data = []
    for u in all_users:
        data.append({
            'id': u.id,
            'username': u.username,
            'email': u.email,
            'date_joined': u.date_joined.strftime('%Y-%m-%d'),
            'is_active': u.is_active,
        })
    return JsonResponse({'contacts': data})

@login_required
def budget_check(request):
    """JSON endpoint returning current month budget usage for the add-expense warning."""
    now = timezone.now()
    budget_obj = Budget.objects.filter(
        user=request.user,
        month__year=now.year,
        month__month=now.month
    ).first()

    budget_amount = float(budget_obj.monthly_budget) if budget_obj else 0

    total_spent = Expense.objects.filter(
        user=request.user,
        transaction_type='expense',
        date__year=now.year,
        date__month=now.month
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    total_spent = float(total_spent)

    remaining = budget_amount - total_spent
    percentage = (total_spent / budget_amount * 100) if budget_amount > 0 else 0

    return JsonResponse({
        'budget_amount': budget_amount,
        'total_spent': total_spent,
        'remaining': remaining,
        'percentage': round(percentage, 1),
    })

def some_view(request):
    # do something
    messages.success(request, "Action completed!")
    return redirect('notifications')  # redirect anywhere you want