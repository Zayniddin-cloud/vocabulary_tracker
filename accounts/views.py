from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import CustomUserCreationForm, CustomAuthenticationForm


def register_view(request):
    """
    Ro'yxatdan o'tish sahifasi
    """
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Xush kelibsiz, {user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Xatolik yuz berdi. Iltimos, qaytadan urinib ko'ring.")
    else:
        form = CustomUserCreationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """
    Kirish sahifasi
    """
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Xush kelibsiz, {username}!")
                return redirect('dashboard')
            else:
                messages.error(request, "Username yoki parol noto'g'ri.")
        else:
            messages.error(request, "Username yoki parol noto'g'ri.")
    else:
        form = CustomAuthenticationForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    """
    Chiqish
    """
    logout(request)
    messages.info(request, "Tizimdan muvaffaqiyatli chiqdingiz.")
    return redirect('login')


@login_required(login_url='login')
def dashboard_view(request):
    """
    Asosiy sahifa (faqat login qilganlar)
    """
    # YANGI: Test tekshiruvi
    from testing.services import TestService

    service = TestService(request.user)

    # Faol test bormi?
    active_test = service.get_active_test()
    if active_test:
        messages.info(request, "📝 Sizda tugallanmagan test bor!")
        return redirect('take_test', test_id=active_test.id)

    # Yangi test kerakmi?
    should_test = service.should_take_test()

    # Vocabulary statistikasi
    from vocabulary.models import Vocabulary
    total_words = Vocabulary.objects.filter(user=request.user).count()

    context = {
        'user': request.user,
        'should_test': should_test,
        'total_words': total_words,
    }

    return render(request, 'accounts/dashboard.html', context)