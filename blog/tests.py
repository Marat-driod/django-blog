from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APITestCase

from .models import Article, Comment, Tag


class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("marat", password="pass12345")

    def test_article_str(self):
        article = Article.objects.create(
            author=self.user, title="Hello world", content="text"
        )
        self.assertEqual(str(article), "Hello world")

    def test_tag_str(self):
        tag = Tag.objects.create(name="Python", slug="python")
        self.assertEqual(str(tag), "Python")

    def test_article_tags_many_to_many(self):
        article = Article.objects.create(
            author=self.user, title="Hello world", content="text"
        )
        tag = Tag.objects.create(name="Python", slug="python")
        article.tags.add(tag)
        self.assertEqual(article.tags.count(), 1)
        self.assertEqual(tag.articles.count(), 1)

    def test_comment_belongs_to_article(self):
        article = Article.objects.create(
            author=self.user, title="Hello world", content="text"
        )
        Comment.objects.create(article=article, author=self.user, text="Nice")
        self.assertEqual(article.comments.count(), 1)


class ArticleViewTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user("author", password="pass12345")
        self.other = User.objects.create_user("other", password="pass12345")
        self.article = Article.objects.create(
            author=self.author, title="Author article", content="text"
        )

    def test_list_shows_only_published(self):
        Article.objects.create(
            author=self.author,
            title="Hidden draft",
            content="text",
            is_published=False,
        )
        response = self.client.get(reverse("article-list"))
        self.assertContains(response, "Author article")
        self.assertNotContains(response, "Hidden draft")

    def test_detail_page_opens(self):
        response = self.client.get(
            reverse("article-detail", args=[self.article.pk])
        )
        self.assertEqual(response.status_code, 200)

    def test_create_requires_login(self):
        response = self.client.get(reverse("article-create"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login/", response.url)

    def test_create_article_sets_author(self):
        self.client.login(username="author", password="pass12345")
        response = self.client.post(
            reverse("article-create"),
            {"title": "New article", "content": "body", "is_published": True},
        )
        self.assertEqual(response.status_code, 302)
        created = Article.objects.get(title="New article")
        self.assertEqual(created.author, self.author)

    def test_short_title_is_rejected(self):
        self.client.login(username="author", password="pass12345")
        response = self.client.post(
            reverse("article-create"),
            {"title": "abc", "content": "body", "is_published": True},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Article.objects.filter(title="abc").exists())

    def test_author_can_edit(self):
        self.client.login(username="author", password="pass12345")
        response = self.client.get(
            reverse("article-update", args=[self.article.pk])
        )
        self.assertEqual(response.status_code, 200)

    def test_other_user_cannot_edit(self):
        self.client.login(username="other", password="pass12345")
        response = self.client.get(
            reverse("article-update", args=[self.article.pk])
        )
        self.assertEqual(response.status_code, 403)

    def test_other_user_cannot_delete(self):
        self.client.login(username="other", password="pass12345")
        response = self.client.post(
            reverse("article-delete", args=[self.article.pk])
        )
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Article.objects.filter(pk=self.article.pk).exists())

    def test_register_creates_user(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "newuser",
                "email": "new@example.com",
                "password1": "Str0ngPass!2026",
                "password2": "Str0ngPass!2026",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username="newuser").exists())


class ArticleApiTests(APITestCase):
    def setUp(self):
        self.author = User.objects.create_user("author", password="pass12345")
        self.other = User.objects.create_user("other", password="pass12345")
        self.article = Article.objects.create(
            author=self.author, title="Author article", content="text"
        )

    def test_list_is_public(self):
        response = self.client.get(reverse("api-article-list"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)

    def test_create_requires_authentication(self):
        response = self.client.post(
            reverse("api-article-list"),
            {"title": "From API", "content": "body"},
        )
        self.assertIn(response.status_code, (401, 403))

    def test_create_with_authentication(self):
        self.client.force_authenticate(user=self.author)
        response = self.client.post(
            reverse("api-article-list"),
            {"title": "From API", "content": "body"},
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["author"], "author")

    def test_other_user_cannot_delete(self):
        self.client.force_authenticate(user=self.other)
        response = self.client.delete(
            reverse("api-article-detail", args=[self.article.pk])
        )
        self.assertEqual(response.status_code, 403)

    def test_author_can_delete(self):
        self.client.force_authenticate(user=self.author)
        response = self.client.delete(
            reverse("api-article-detail", args=[self.article.pk])
        )
        self.assertEqual(response.status_code, 204)

    def test_token_endpoint_returns_token(self):
        response = self.client.post(
            reverse("api-token"),
            {"username": "author", "password": "pass12345"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("token", response.data)
