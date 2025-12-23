from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse, HttpResponseRedirect
from .models import Question, Choice, Profile, Vote
from django.template import loader
from django.urls import reverse
from django.utils import timezone
from django.views import generic
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from .forms import QuestionForm





class IndexView(generic.ListView):
    template_name = 'polls/index.html'
    context_object_name = 'latest_question_list'

    def get_queryset(self):
        return Question.objects.order_by('-pub_date')
    
def index(request):
    # Получаем все вопросы, опубликованные до текущего момента
    questions = Question.objects.filter(pub_date__lte=timezone.now())

    # Если пользователь НЕ админ — показываем только активные (не просроченные)
    if not request.user.is_staff:
        # Рассчитываем, просрочен ли вопрос: pub_date + lifetime_hours < сейчас?
        from datetime import timedelta
        questions = [
            q for q in questions
            if q.pub_date + timedelta(hours=q.lifetime_hours) >= timezone.now()
        ]
    else:
        # Админам показываем все (можно пометить просроченные)
        questions = list(questions)

    # Сортируем по дате (новые выше)
    questions.sort(key=lambda x: x.pub_date, reverse=True)

    return render(request, 'polls/index.html', {'questions': questions})

def question_detail(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    
    # Если вопрос просрочен и пользователь не админ — 404
    if not question.is_active() and not request.user.is_staff:
        from django.http import Http404
        raise Http404("Вопрос больше не доступен.")
    
    # Получаем голос пользователя (если есть)
    user_vote = None
    if request.user.is_authenticated:
        try:
            user_vote = Vote.objects.get(user=request.user, question=question)
        except Vote.DoesNotExist:
            user_vote = None

    # Считаем результаты
    total_votes = Vote.objects.filter(question=question).count()
    choices = []
    for choice in question.choice_set.all():
        votes = Vote.objects.filter(question=question, choice=choice).count()
        percent = round(votes / total_votes * 100, 1) if total_votes > 0 else 0
        choices.append({
            'choice': choice,
            'votes': votes,
            'percent': percent,
            'is_user_choice': user_vote and user_vote.choice == choice
        })

    return render(request, 'polls/question_detail.html', {
        'question': question,
        'choices': choices,
        'user_has_voted': user_vote is not None,
        'total_votes': total_votes,
    })


@login_required
def vote(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    
    # Проверка: если пользователь уже голосовал — не даём ещё раз
    if Vote.objects.filter(user=request.user, question=question).exists():
        messages.warning(request, "Вы уже голосовали в этом опросе.")
        return redirect('polls:question_detail', question_id=question.id)

    try:
        selected_choice = question.choice_set.get(pk=request.POST['choice'])
    except (KeyError, Choice.DoesNotExist):
        messages.error(request, "Вы не выбрали вариант ответа.")
        return redirect('polls:question_detail', question_id=question.id)

    # Создаём запись о голосе
    Vote.objects.create(
        user=request.user,
        question=question,
        choice=selected_choice
    )
    return redirect('polls:question_detail', question_id=question.id)


class DetailView(generic.DetailView):
    model = Question
    template_name = 'polls/detail.html'


class ResultsView(generic.DetailView):
    model = Question
    template_name = 'polls/results.html'


def vote(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    try:
        selected_choice = question.choice_set.get(pk=request.POST['choice'])
    except (KeyError, Choice.DoesNotExist):
        return render(request, 'polls/detail.html', {
            'question': question,
            'error_message': 'вы не сделали выбор'
        })
    else:
        selected_choice.votes += 1
        selected_choice.save()
        return HttpResponseRedirect(reverse('polls:results', args=(question.id,)))


def register_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        avatar = request.FILES.get('avatar')  # Получаем файл аватарки

        user = User.objects.create_user(username=username, password=password)
        Profile.objects.create(user=user, avatar=avatar)  # Сохраняем аватар, если есть

        login(request, user)
        return redirect('polls:profile')

    return render(request, 'polls/register.html')


def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('polls:profile')

    return render(request, 'polls/login.html')


@login_required
def profile_view(request):
    profile, created = Profile.objects.get_or_create(user=request.user)
    return render(request, 'polls/profile.html', {'profile': profile})


@login_required
def edit_profile_view(request):
    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        profile.bio = request.POST.get('bio', '')
        if 'avatar' in request.FILES:
            profile.avatar = request.FILES['avatar']
        profile.save()
        return redirect('polls:profile')

    return render(request, 'polls/edit_profile.html', {'profile': profile})


def logout_view(request):
    logout(request)
    return redirect('polls:login')

@login_required
def delete_profile_view(request):
    if request.method == 'POST':
        # Удаляем пользователя — профиль удалится автоматически из-за on_delete=models.CASCADE
        user = request.user
        user.delete()
        messages.success(request, "Ваш профиль был успешно удалён.")
        return redirect('polls:register')  # или на главную, например 'polls:home'

    return render(request, 'polls/delete_profile_confirm.html')

@login_required
def create_question_view(request):
    if request.method == 'POST':
        form = QuestionForm(request.POST, request.FILES)
        if form.is_valid():
            question = form.save(commit=False)
            question.save()  # Сохраняем вопрос

            # Сохраняем варианты ответов
            choices = [
                form.cleaned_data['choice1'],
                form.cleaned_data['choice2'],
            ]
            for choice_text in choices:
                if choice_text.strip():  # пропускаем пустые
                    question.choice_set.create(choice_text=choice_text.strip())

            messages.success(request, "Опрос успешно создан!")
            return redirect('polls:question_detail', question_id=question.id)
    else:
        form = QuestionForm()

    return render(request, 'polls/create_question.html', {'form': form})

