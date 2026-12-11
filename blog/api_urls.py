from django.urls import include, path
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework.routers import DefaultRouter

from .api_views import ArticleViewSet, CommentViewSet, TagViewSet

router = DefaultRouter()
router.register("articles", ArticleViewSet, basename="api-article")
router.register("comments", CommentViewSet, basename="api-comment")
router.register("tags", TagViewSet, basename="api-tag")

urlpatterns = [
    path("token/", obtain_auth_token, name="api-token"),
    path("", include(router.urls)),
]
