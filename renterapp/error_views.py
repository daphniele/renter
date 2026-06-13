from django.shortcuts import render


def erro_400(request, exception=None):
    return render(request, '400.html', status=400)


def erro_403(request, exception=None):
    return render(request, '403.html', status=403)


def erro_404(request, exception=None):
    return render(request, '404.html', status=404)


def erro_500(request):
    return render(request, '500.html', status=500)
