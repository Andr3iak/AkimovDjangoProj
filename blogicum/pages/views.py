from django.shortcuts import render
from django.views.generic import TemplateView


class AboutView(TemplateView):
    template_name = 'pages/about.html'


class RulesView(TemplateView):
    template_name = 'pages/rules.html'


# Обработчик CSRF-ошибки (сигнатура: request, reason)
def csrf_failure(request, reason=''):
    return render(request, 'pages/403csrf.html', status=403)


# Обработчики ошибок
def handler403(request, exception=None):
    return render(request, 'pages/403csrf.html', status=403)


def handler404(request, exception=None):
    return render(request, 'pages/404.html', status=404)


def handler500(request):
    return render(request, 'pages/500.html', status=500)
