from django.shortcuts import render, redirect
from .models import Constellations, Stars, Planets, Moons, Astronomers, Discoveries, Profile,  ModerationQueue, Notification
from django.shortcuts import get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.models import User
from .forms import StarForm
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator


def register(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        password2 = request.POST['password2']
        
        if password != password2:
            messages.error(request, 'Пароли не совпадают')
            return redirect('register')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Имя пользователя уже занято')
            return redirect('register')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email уже используется')
            return redirect('register')
        
        # Создаем пользователя
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )
        
        # Создаем профиль
        Profile.objects.create(user=user)
        
        messages.success(request, 'Регистрация прошла успешно! Теперь вы можете войти.')
        return redirect('login')
    
    return render(request, 'kosmos_app/register.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Добро пожаловать, {username}!')
            return redirect('index')
        else:
            messages.error(request, 'Неверное имя пользователя или пароль')
            return redirect('login')
    
    return render(request, 'kosmos_app/login.html')

def logout_view(request):
    logout(request)
    messages.success(request, 'Вы вышли из системы')
    return redirect('index')

# Create your views here.
def index(request):
    index_data = {
        'title': 'Главная страница',
        'constellations_count': Constellations.objects.count(),
        'stars_count': Stars.objects.count(),
        'planets_count': Planets.objects.count(),
        'moons_count': Moons.objects.count(),
        'astronomers_count': Astronomers.objects.count(),
        'add_planets_index': Planets.objects.all()[:3],
        'random_astronomer': Astronomers.objects.order_by('?').first(),
    }

    return render(request, 'kosmos_app/index.html', index_data)

def constellations(request):
    constellations = Constellations.objects.all()

    constellations_data = {
        'title': 'Созвездия',
        'constellation': constellations,
    }

    return render(request, 'kosmos_app/constellations.html', constellations_data)

def stars(request):
    stars = Stars.objects.all()

    stars_data = {
        'title': 'Звёзды',
        'stars': stars,
    }

    return render(request, 'kosmos_app/stars.html', stars_data)

def planets(request):
    planets = Planets.objects.all()

    planets_data = {
        'title': 'Планеты',
        'planets': planets,
    }

    return render(request, 'kosmos_app/planets.html', planets_data)

def moons(request):
    moons = Moons.objects.all()
    moons_data = {
        'title': 'Спутники',
        'moons': moons,
    }

    return render(request, 'kosmos_app/moons.html', moons_data)

def astronomers(request):
    astronomers = Astronomers.objects.all()
    astronomers_data = {
        'title': 'Астрономы',
        'astronomers': astronomers,
    }

    return render(request, 'kosmos_app/astronomers.html', astronomers_data)

@login_required
def add_star_request(request):
    if request.method == 'POST':
        form = StarForm(request.POST)
        if form.is_valid():
            # Преобразуем данные в JSON-совместимый формат
            data = form.cleaned_data.copy()
            
            # Преобразуем объект Constellations в его ID
            if 'constellations_id' in data and hasattr(data['constellations_id'], 'constellations_id'):
                data['constellations_id'] = data['constellations_id'].constellations_id
            
            # Преобразуем Decimal в float/string (для JSON)
            if 'magnitude' in data and data['magnitude']:
                data['magnitude'] = float(data['magnitude'])
            if 'distance_ly' in data and data['distance_ly']:
                data['distance_ly'] = float(data['distance_ly'])
            
            ModerationQueue.objects.create(
                object_type='star',
                data=data,
                proposed_by=request.user
            )
            messages.success(request, 'Ваша заявка отправлена на модерацию!')
            return redirect('index')
    else:
        form = StarForm()
    
    return render(request, 'kosmos_app/add_request.html', {
        'form': form,
        'title': 'Предложить звезду'
    })

@login_required
def my_requests(request):
    requests_list = ModerationQueue.objects.filter(proposed_by=request.user).order_by('-created_at')
    
    paginator = Paginator(requests_list, 10)
    page_number = request.GET.get('page')
    requests_page = paginator.get_page(page_number)
    
    return render(request, 'kosmos_app/my_requests.html', {
        'requests': requests_page,
        'title': 'Мои заявки'
    })

@login_required
def moderation_panel(request):
    # Проверяем, что пользователь администратор
    if not request.user.is_staff:
        messages.error(request, 'Доступ запрещен. Только для администраторов.')
        return redirect('index')
    
    # Статистика
    pending_count = ModerationQueue.objects.filter(status='pending').count()
    approved_count = ModerationQueue.objects.filter(status='approved').count()
    rejected_count = ModerationQueue.objects.filter(status='rejected').count()
    
    # Заявки на модерацию
    pending_requests = ModerationQueue.objects.filter(status='pending').order_by('-created_at')
    
    return render(request, 'kosmos_app/moderation_panel.html', {
        'pending_requests': pending_requests,
        'pending_count': pending_count,
        'approved_count': approved_count,
        'rejected_count': rejected_count,
    })

@login_required
def moderate_request(request, request_id):
    if not request.user.is_staff:
        messages.error(request, 'Доступ запрещен')
        return redirect('index')
    
    mod_request = get_object_or_404(ModerationQueue, id=request_id)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'approve':
            try:
                if mod_request.object_type == 'star':
                    data = mod_request.data
                    Stars.objects.create(
                        name=data['name'],
                        constellations_id_id=data['constellations_id'],
                        type=data['type'],
                        magnitude=data['magnitude'],
                        distance_ly=data['distance_ly'],
                        notes=data.get('notes', '')
                    )
                
                elif mod_request.object_type == 'planet':
                    data = mod_request.data
                    Planets.objects.create(
                        name=data['name'],
                        type=data['type'],
                        star_id_id=data['star_id'],
                        mass_earth=data['mass_earth'],
                        discovery_year=data['discovery_year'],
                        notes=data.get('notes', '')
                    )
                
                mod_request.status = 'approved'
                mod_request.reviewed_at = timezone.now()
                mod_request.save()
                
                # ✅ Уведомление об одобрении
                Notification.objects.create(
                    user=mod_request.proposed_by,
                    title='✅ Заявка одобрена!',
                    message=f'Ваша заявка на добавление {mod_request.get_object_type_display()} "{mod_request.data.get("name")}" была одобрена и добавлена в базу данных.'
                )
                
                messages.success(request, f'Заявка #{request_id} одобрена')
                
            except Exception as e:
                messages.error(request, f'Ошибка: {str(e)}')
        
        elif action == 'reject':
            comment = request.POST.get('comment', '')
            mod_request.status = 'rejected'
            mod_request.comment = comment
            mod_request.reviewed_at = timezone.now()
            mod_request.save()
            
            # ❌ Уведомление об отклонении
            Notification.objects.create(
                user=mod_request.proposed_by,
                title='❌ Заявка отклонена',
                message=f'Ваша заявка на добавление {mod_request.get_object_type_display()} "{mod_request.data.get("name")}" была отклонена. Причина: {comment}'
            )
            
            messages.warning(request, f'Заявка #{request_id} отклонена')
        
        return redirect('moderation_panel')
    
    return render(request, 'kosmos_app/moderate_request.html', {
        'request': mod_request,
    })

@login_required
def notifications(request):
    notif_list = Notification.objects.filter(user=request.user).order_by('-created_at')
    
    # Отмечаем все как прочитанные
    notif_list.filter(is_read=False).update(is_read=True)
    
    paginator = Paginator(notif_list, 20)
    page_number = request.GET.get('page')
    notifications_page = paginator.get_page(page_number)
    
    return render(request, 'kosmos_app/notifications.html', {
        'notifications': notifications_page,
        'title': 'Уведомления'
    })