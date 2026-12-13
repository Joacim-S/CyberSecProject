from django.db.models import F
from django.template import loader
from django.http import HttpResponseRedirect, HttpResponseForbidden
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views import generic
from django.contrib.auth import authenticate, login, logout, password_validation
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required


from .models import Choice, Question
from django.utils import timezone


def index(request):
    latest_question_list = Question.objects.order_by("-pub_date")[:5]

    if request.method == "POST":
        search_query = request.POST.get('query')

        #This is the flawed method
        sql_query = "SELECT * FROM polls_question WHERE question_text LIKE '%%%s%%'" % search_query
        latest_question_list = Question.objects.raw(sql_query)

        #This is the fixed method
        #latest_question_list = Question.objects.filter(question_text__contains = search_query)

    user = None
    if request.user.is_authenticated:
        user = request.user
    context = {"latest_question_list": latest_question_list, "user": user}
    return render(request, "polls/index.html", context)

def detailView(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    user = None
    if request.user.is_authenticated:
        user = request.user
    return render(
        request,
        "polls/detail.html",
        {
            "question": question,
            "user": user,
        },
    )


class ResultsView(generic.DetailView):
    model = Question
    template_name = "polls/results.html"

def vote(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    try:
        selected_choice = question.choice_set.get(pk=request.POST["choice"])
    except (KeyError, Choice.DoesNotExist):
        # Redisplay the question voting form.
        return render(
            request,
            "polls/detail.html",
            {
                "question": question,
                "error_message": "You didn't select a choice.",
            },
        )
    else:
        selected_choice.votes = F("votes") + 1
        selected_choice.save()
        # Always return an HttpResponseRedirect after successfully dealing
        # with POST data. This prevents data from being posted twice if a
        # user hits the Back button.
        return HttpResponseRedirect(reverse("polls:results", args=(question.id,)))

def loginView(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("polls:index"))
        else:
            
            return render(
                request,
                "polls/login.html",
                {
                    "error_message": "Invalid username or password.",
                },
            )
    return render(request, "polls/login.html")

def logoutView(request):
    logout(request)
    return HttpResponseRedirect(reverse("polls:index"))

def registerView(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        if User.objects.filter(username=username).exists():
            return render(
                request,
                "polls/register.html",
                {
                    "error_message": "Username is taken.",
                },
            )

        #This block prevents user creation witha a weak password.
        '''
        try:
            user = User(username=username, password=password)
            password_validation.validate_password(password, user)
        except password_validation.ValidationError as e:
            return render(
                request,
                "polls/register.html",
                {
                    "error_message": e.messages[0],
                },
            )
        '''
        user = User.objects.create_user(username=username, password=password)
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("polls:index"))
        else:
            return render(
                request,
                "polls/register.html",
                {
                    "error_message": "Failed to create user.",
                },
            )
    return render(request, "polls/register.html")

@login_required
def createView(request):
    if request.method == "POST":
        question_text = request.POST.get('question_text').strip()
        option1 = request.POST.get('option1').strip()
        option2 = request.POST.get('option2').strip()
        option3 = request.POST.get('option3').strip()
        if not question_text or not option1 or not option2:
            return render(
                request,
                "polls/create.html",
                {
                    "error_message": "Provide a question and at least options 1 and 2.",
                },
            )
        question = Question.objects.create(question_text=question_text, pub_date=timezone.now(), user=request.user)
        Choice.objects.create(question=question, choice_text=option1)
        Choice.objects.create(question=question, choice_text=option2)
        if option3:
            Choice.objects.create(question=question, choice_text=option3)
        return HttpResponseRedirect(reverse("polls:detail", args=(question.id,)))
    return render(request, "polls/create.html")

@require_POST
@login_required
def deleteView(request, question_id):
    ''' #Adding this block fixes the flaw.
    if request.user.id != get_object_or_404(Question, pk=question_id).user_id:
        return HttpResponseForbidden("Only the creator of a poll can delete it.")
    '''
    q = get_object_or_404(Question, pk=question_id)
    q.delete()
    return HttpResponseRedirect(reverse("polls:index"))
