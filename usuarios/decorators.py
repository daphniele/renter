from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


def proprietario_required(view_func):
    @login_required
    @wraps(view_func)
    def wrapped_view(request, *args, **kwargs):
        if request.user.eh_proprietario:
            return view_func(request, *args, **kwargs)

        messages.error(request, 'Esta area e exclusiva para contas de proprietario.')
        return redirect('usuarios:minha_conta')

    return wrapped_view
