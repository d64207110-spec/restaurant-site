from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
# Импортируем модель отзывов (которую мы создали в models.py)
from .models import Review, Profile
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login



tovarlar = [
    {
        "id": 1,
        "nomi": "pizza Margherita",
        "narxi": "65 000 so'm",
        "rasm": "pizza.jpg",
        "tavsif": "Классическая итальянская пицца с томатным соусом, сыром моцарелла и свежим базиликом."
    },
    {
        "id": 2,
        "nomi": "Cheeseburger",
        "narxi": "55 000 so'm",
        "rasm": "bur.jpg",
        "tavsif": "Juicy cheeseburger with beef patty, Cheddar cheese, lettuce, tomatoes and signature sauce."
    },
    {
        "id": 3,
        "nomi": "Steak",
        "narxi": "150 000 so'm",
        "rasm": "https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=1200",
        "tavsif": "Стейк из говядины средней прожарки с картофелем и овощами."
    },
    {
        "id": 4,
        "nomi": "салат от шефа",
        "narxi": "48 000 so'm",
        "rasm": "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=1200",
        "tavsif": "Свежий салат с курицей, листьями салата, сыром Пармезан и соусом Цезарь."
    },
    {
        "id": 5,
        "nomi": "Суши",
        "narxi": "489 000 so'm",
        "rasm": "https://images.unsplash.com/photo-1553621042-f6e147245754?w=1200",
        "tavsif": "Суши с крабом, короче вкусно и бла бла бла"
    }
]

ichimliklar = [
    {
        "id": 101,  # Сделали ID уникальными, чтобы они не пересекались с едой
        "nomi": "Coca-Cola",
        "narxi": "15 000 so'm",
        "rasm": "3.jpg",
        "tavsif": "Освежающая Coca-Cola 0.5L"
    },
    {
        "id": 102,
        "nomi": "Fanta",
        "narxi": "15 000 so'm",
        "rasm": "fanta.jpg",
        "tavsif": "Апельсиновая Fanta 0.5L"
    },
    {
        "id": 103,
        "nomi": "Pepsi",
        "narxi": "15 000 so'm",
        "rasm": "pepsi.jpg",
        "tavsif": "Pepsi 0.5L"
    },
    {
        "id": 104,
        "nomi": "Сок",
        "narxi": "20 000 so'm",
        "rasm": "juice.jpg",
        "tavsif": "Натуральный фруктовый сок"
    },
    {
        "id": 105,
        "nomi": "Вода",
        "narxi": "8 000 so'm",
        "rasm": "water.jpg",
        "tavsif": "Минеральная вода"
    }
]

def kirish(request):
    # Получаем текст из строки поиска
    query = request.GET.get('q', '').strip()
    
    # Если поиск не пустой, фильтруем список
    filtered_tovarlar = tovarlar
    if query:
        filtered_tovarlar = [
            item for item in tovarlar 
            if query.lower() in item['nomi'].lower()
        ]

    return render(request, "tovarlar.html", {
        "tovarlar": filtered_tovarlar,
        "query": query  
    })

def info(request, id):
    tovar = None

    # Ищем товар
    for item in (tovarlar + ichimliklar):
        if item["id"] == id:
            tovar = item
            break

    if not tovar:
        return redirect("home")

    # Добавление отзыва
    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect("login")

        text = request.POST.get("text", "").strip()

        if text:
            Review.objects.create(
                tovar_id=id,
                user=request.user,
                text=text
            )

        return redirect("info", id=id)

    # Получаем отзывы
    reviews = Review.objects.filter(tovar_id=id).order_by("-created_at")

    return render(request, "tovarlar_info.html", {
        "tovar": tovar,
        "reviews": reviews
    })

def ichimlik(request):
    # Добавили простой поиск и для напитков тоже
    query = request.GET.get('q', '').strip()
    filtered_ichimliklar = ichimliklar
    
    if query:
        filtered_ichimliklar = [
            item for item in ichimliklar 
            if query.lower() in item['nomi'].lower()
        ]

    return render(request, "ichimlik.html", {
        "tovarlar": filtered_ichimliklar,
        "query": query
    })
@login_required
def profile(request):
    reviews = Review.objects.filter(user=request.user).order_by("-created_at")

    return render(request, "profile.html", {
        "reviews": reviews
    })


@login_required
def edit_profile(request):
    profile = request.user.profile

    if request.method == "POST":
        avatar = request.FILES.get("avatar")

        if avatar:
            profile.avatar = avatar
            profile.save()

        return redirect("profile")

    return render(request, "edit_profile.html")
def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("home")

    else:
        form = UserCreationForm()

    return render(request, "register.html", {
        "form": form
    })