from allauth.account.signals import email_confirmed
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.dispatch import receiver
from django.http.response import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import FormView

from core.models import Profile, SupportTicket
from quiz.models import Result as QResult
from safmeds.models import Result as SResult

from .forms import SupportResponseForm, SupportTicketForm, UserUpdateForm


@receiver(email_confirmed)
def email_confirmed_(request, email_address, **kwargs):
    user = email_address.user
    user.email_verified = True

    user.save()


@login_required
def user_profile(request):
    profile = Profile.objects.select_related("user").get(user=request.user.id)
    name = ""
    if request.user.first_name:
        name = request.user.first_name
    else:
        name = request.user.username
    data = profile.data
    quiz_results = QResult.objects.filter(user=request.user.id)
    safmeds_results = SResult.objects.filter(user=request.user.id)
    tickets = SupportTicket.objects.filter(user=request.user.id)
    title = f"Welcome back, {name}!"
    subtitle = ""
    blurb = ""
    context = {
        "title": title,
        "subtitle": subtitle,
        "blurb": blurb,
        "data": data,
        "quizzes": quiz_results,
        "safmeds_attempts": safmeds_results,
        "tickets": tickets,
    }
    return render(request, "profile.html", context)

@login_required()
def edit_profile(request):
    if request.method == "POST":
        form = UserUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect("/account")

    else:
        form = UserUpdateForm(instance=request.user)
        context = {"form": form}
        return render(request, "update_profile.html", context)


class ContactUs(FormView, LoginRequiredMixin):
    form_class = SupportTicketForm
    template_name = "contact_us.html"
    success_url = "/thanks/"

    def form_valid(self, form):
        form.instance.user = self.request.user
        form.instance.save()
        return super().form_valid(form)

def thanks(request):
    return render(request, "thanks.html")

@login_required()
def view_support_ticket(request, pk):
    ticket = get_object_or_404(SupportTicket, pk=pk)
    if ticket.user != request.user:
        return HttpResponseForbidden()
    else:
        messages = [[ticket.user, ticket.message]]
        for message in ticket.supportresponse_set.all():
            messages.append([message.user, message.message])
        form = None
        if request.method == "POST":
            form = SupportResponseForm(request.POST)
            if form.is_valid():
                response = form.save(commit=False)
                response.user = request.user
                if request.POST.get("closed"):
                    response.closed = True
                response.save()
                messages = [[ticket.user, ticket.message]]
                for message in ticket.supportresponse_set.all():
                    messages.append([message.user, message.message])
                if not ticket.closed:
                    form = SupportResponseForm({"ticket": pk})
            elif not form.is_valid() and request.POST.get("close"):
                ticket.closed = True
                ticket.save()
        else:
            if not ticket.closed:
                form = SupportResponseForm({"ticket":pk})

    return render(request, "support_ticket.html", {"messages": messages,"form":form})
