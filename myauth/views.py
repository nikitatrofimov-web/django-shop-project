from django.contrib.auth.views import LogoutView, LoginView
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render, redirect
from django.urls import reverse_lazy, reverse
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import CreateView, DetailView, ListView, UpdateView
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Profile



class UserListView(ListView):
    model = User
    template_name = "myauth/users_list.html"
    context_object_name = "users"


class UserDetailView(DetailView):
    model = User
    template_name = "myauth/user_detail.html"
    context_object_name = "user_info"


class AboutMeView(LoginRequiredMixin, UpdateView):
    model = Profile
    fields = ("avatar", "bio")
    template_name = "myauth/about_me.html"
    success_url = reverse_lazy("myauth:about-me")

    def get_object(self, queryset=None):
        return self.request.user.profile


class ProfileUpdateView(UserPassesTestMixin, UpdateView):
    model = Profile
    fields = ("avatar", "bio")
    template_name = "myauth/profile_update.html"

    def get_success_url(self):
        return reverse("myauth:user_detail", kwargs={"pk": self.object.user.pk})

    def test_func(self):
        profile = self.get_object()
        return self.request.user.is_staff or self.request.user == profile.user

class RegisterView(CreateView):
    template_name = "myauth/register.html"
    form_class = UserCreationForm
    success_url = reverse_lazy("myauth:login")



class MyLogoutView(LogoutView):
    next_page = reverse_lazy('myauth:login')



def set_cookie_view(request: HttpRequest) -> HttpResponse:
    response = HttpResponse('Cookie_set')
    response.set_cookie('fizz', 'buzz', max_age=1600)
    return response


def get_cookie_view(request: HttpRequest) -> HttpResponse:
    value = request.COOKIES.get("fizz", 'default value')
    return HttpResponse(f'Cookie value:{value!r}')


def set_session_view(request: HttpRequest) -> HttpResponse:
    request.session['foobar'] = 'spameggs'
    return HttpResponse('session set')


def get_session_view(request: HttpRequest) -> HttpResponse:
    value = request.session.get('foobar', 'default')
    return HttpResponse(f'session value {value!r}')