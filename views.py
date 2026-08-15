from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .models import Task, Bid, Profile


def home(request):
    tasks = Task.objects.filter(status='Open').order_by('-created_at')

    return render(request, 'tasks/home.html', {
        'tasks': tasks
    })


def register(request):

    if request.method == 'POST':

        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')
        role = request.POST.get('role')

        # التحقق من الحقول الفارغة
        if not username or not email or not password or not confirm_password or not role:
            messages.error(
                request,
                'يرجى ملء جميع الحقول.'
            )
            return render(request, 'tasks/register.html')

        # التحقق من اسم المستخدم
        if User.objects.filter(username__iexact=username).exists():
            messages.error(
                request,
                'اسم المستخدم هذا موجود بالفعل.'
            )
            return render(request, 'tasks/register.html')

        # التحقق من تطابق كلمات المرور
        if password != confirm_password:
            messages.error(
                request,
                'كلمتا المرور غير متطابقتين.'
            )
            return render(request, 'tasks/register.html')

        # إنشاء المستخدم
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        # إنشاء الملف الشخصي
        Profile.objects.create(
            user=user,
            role=role
        )

        # تسجيل الدخول
        login(request, user)

        return redirect('home')

    return render(request, 'tasks/register.html')


def user_login(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('home')

        messages.error(
            request,
            'اسم المستخدم أو كلمة المرور غير صحيحة.'
        )

    return render(request, 'tasks/login.html')


def user_logout(request):
    logout(request)
    return redirect('home')


@login_required
def create_task(request):

    if request.user.profile.role != 'client':

        messages.error(
            request,
            'فقط العملاء يمكنهم نشر المهام.'
        )

        return redirect('home')

    if request.method == 'POST':

        title = request.POST.get('title')
        description = request.POST.get('description')
        category = request.POST.get('category')
        budget = request.POST.get('budget')

        Task.objects.create(
            title=title,
            description=description,
            category=category,
            budget=budget,
            created_by=request.user
        )

        messages.success(
            request,
            'تم إنشاء المهمة بنجاح.'
        )

        return redirect('home')

    return render(request, 'tasks/create_task.html')


def task_detail(request, task_id):

    task = Task.objects.get(id=task_id)

    return render(request, 'tasks/task_detail.html', {
        'task': task
    })


@login_required
def create_bid(request, task_id):

    if request.user.profile.role != 'freelancer':

        messages.error(
            request,
            'فقط المستقلون يمكنهم تقديم العروض.'
        )

        return redirect(
            'task_detail',
            task_id=task_id
        )

    task = Task.objects.get(id=task_id)

    if task.status != 'Open':

        messages.error(
            request,
            'هذه المهمة لم تعد مفتوحة لتقديم العروض.'
        )

        return redirect(
            'task_detail',
            task_id=task.id
        )

    if task.created_by == request.user:

        messages.error(
            request,
            'لا يمكنك تقديم عرض على مهمتك الخاصة.'
        )

        return redirect(
            'task_detail',
            task_id=task.id
        )

    if request.method == 'POST':

        amount = request.POST.get('amount')
        message = request.POST.get('message')

        Bid.objects.create(
            task=task,
            freelancer=request.user,
            amount=amount,
            message=message
        )

        messages.success(
            request,
            'تم إرسال عرضك بنجاح.'
        )

        return redirect(
            'task_detail',
            task_id=task.id
        )

    return render(request, 'tasks/create_bid.html', {
        'task': task
    })


@login_required
def task_bids(request, task_id):

    task = Task.objects.get(id=task_id)

    if task.created_by != request.user:

        messages.error(
            request,
            'غير مسموح لك بمشاهدة هذه العروض.'
        )

        return redirect(
            'task_detail',
            task_id=task.id
        )

    bids = task.bids.all().order_by('-created_at')

    return render(request, 'tasks/task_bids.html', {
        'task': task,
        'bids': bids
    })


@login_required
def choose_winner(request, bid_id):

    bid = Bid.objects.get(id=bid_id)
    task = bid.task

    if task.created_by != request.user:

        messages.error(
            request,
            'غير مسموح لك باختيار الفائز.'
        )

        return redirect('home')

    if task.status != 'Open':

        messages.error(
            request,
            'هذه المهمة لم تعد مفتوحة.'
        )

        return redirect(
            'task_detail',
            task_id=task.id
        )

    task.winner = bid.freelancer
    task.status = 'Assigned'
    task.save()

    messages.success(
        request,
        f'تم اختيار {bid.freelancer.username} كفائز بالمشروع.'
    )

    return redirect(
        'task_bids',
        task_id=task.id
    )


@login_required
def my_tasks(request):

    if request.user.profile.role != 'client':

        messages.error(
            request,
            'فقط العملاء يمكنهم مشاهدة مهامهم.'
        )

        return redirect('home')

    tasks = Task.objects.filter(
        created_by=request.user
    ).order_by('-created_at')

    return render(request, 'tasks/my_tasks.html', {
        'tasks': tasks
    })


@login_required
def my_bids(request):

    if request.user.profile.role != 'freelancer':

        messages.error(
            request,
            'فقط المستقلون يمكنهم مشاهدة عروضهم.'
        )

        return redirect('home')

    bids = Bid.objects.filter(
        freelancer=request.user
    ).select_related('task').order_by('-created_at')

    return render(request, 'tasks/my_bids.html', {
        'bids': bids
    })