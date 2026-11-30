import pytest
from django.contrib.auth.models import AnonymousUser, User
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.test import RequestFactory
from django.views import View

from og_django_utils.custom_permissions.decorators import custom_permission_required, require_custom_permission
from og_django_utils.custom_permissions.loader import create_permissions
from og_django_utils.custom_permissions.models import CustomPermission, UserCustomPermissionMixin

urlpatterns = []  # the login redirect needs a URLconf to resolve LOGIN_URL against


@pytest.fixture
def export_permission(settings):
    settings.ROOT_URLCONF = __name__
    settings.CUSTOM_PERMISSIONS_MODULE = "tests.custom_permissions_module"
    create_permissions()
    return CustomPermission.objects.get(codename="export_reports")


@pytest.fixture
def user(db):
    return User.objects.create(username="user")


def reload(user):
    # Django caches permissions on the user instance
    return User.objects.get(pk=user.pk)


@pytest.mark.django_db
def test_create_permissions_from_settings_module(export_permission):
    assert export_permission.name == "Can export reports"
    assert export_permission.content_type.app_label == "custom_permissions"


@pytest.mark.django_db
def test_create_permissions_is_idempotent(export_permission):
    create_permissions()
    assert CustomPermission.objects.filter(codename="export_reports").count() == 1


@pytest.mark.django_db
@pytest.mark.parametrize("perm", ["export_reports", "custom_permissions.export_reports"])
def test_has_custom_perm_accepts_short_and_full_names(export_permission, user, perm):
    user.user_permissions.add(export_permission)
    user = reload(user)
    assert UserCustomPermissionMixin.has_custom_perm(user, perm) is True


@pytest.mark.django_db
@pytest.mark.parametrize("perm", ["export_reports", "custom_permissions.export_reports"])
def test_has_custom_perm_is_false_without_permission(export_permission, user, perm):
    assert UserCustomPermissionMixin.has_custom_perm(user, perm) is False


@require_custom_permission("export_reports")
def function_view(request):
    return HttpResponse("ok")


@custom_permission_required("export_reports")
class ClassView(View):
    def get(self, request):
        return HttpResponse("ok")


VIEWS = [function_view, ClassView.as_view()]


@pytest.mark.django_db
@pytest.mark.parametrize("view", VIEWS)
def test_anonymous_user_is_redirected_to_login(export_permission, view):
    request = RequestFactory().get("/")
    request.user = AnonymousUser()
    assert view(request).status_code == 302


@pytest.mark.django_db
@pytest.mark.parametrize("view", VIEWS)
def test_user_without_permission_gets_403(export_permission, user, view):
    request = RequestFactory().get("/")
    request.user = user
    with pytest.raises(PermissionDenied):
        view(request)


@pytest.mark.django_db
@pytest.mark.parametrize("view", VIEWS)
def test_user_with_permission_is_let_in(export_permission, user, view):
    user.user_permissions.add(export_permission)
    request = RequestFactory().get("/")
    request.user = reload(user)
    assert view(request).status_code == 200
