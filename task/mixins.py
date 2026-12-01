from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied


class HeadOnlyMixin(LoginRequiredMixin):
    """Пускает только начальников отдела."""

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return super().dispatch(request, *args, **kwargs)
        prof = getattr(request.user, "profile", None)
        if not prof or not prof.is_department_head:
            raise PermissionDenied("Доступно только начальникам отдела.")
        return super().dispatch(request, *args, **kwargs)
