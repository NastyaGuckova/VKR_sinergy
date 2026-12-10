# variables/history.py

from django.shortcuts import get_object_or_404, render
from django.contrib.auth.decorators import login_required
from .models import Variable

@login_required
def variable_history_view(request, variable_id):
    variable = get_object_or_404(Variable, pk=variable_id)
    # Получаем ВСЮ историю, от новых к старым
    change_logs = variable.change_logs.all().order_by('-changed_at')

    context = {
        'variable': variable,
        'change_logs': change_logs,
    }
    return render(request, 'partials/variable_history_detail.html', context)