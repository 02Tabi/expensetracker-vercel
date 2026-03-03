from django import forms
from .models import Expense, Budget
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['category', 'description', 'amount', 'transaction_type']


class BudgetForm(forms.ModelForm):
    class Meta:
        model = Budget
        fields = ['monthly_budget', 'month']


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]

