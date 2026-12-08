from django.contrib.auth.models import User
from django.test import TestCase

from .models import Post, Tag


class PostRelationshipTests(TestCase):
    def setUp(self):
        self.author = User.objects.create_user(username="writer")
        self.tag = Tag.objects.create(name="django")

    def test_post_has_one_author_and_many_tags(self):
        post = Post.objects.create(
            author=self.author,
            title="Relationships",
            content="A sample post.",
        )
        post.tags.add(self.tag)

        self.assertEqual(self.author.posts.get(), post)
        self.assertEqual(self.tag.posts.get(), post)
        self.assertEqual(post.tags.get(), self.tag)

    def test_create_post_saves_selected_tags(self):
        response = self.client.post(
            f"/users/{self.author.pk}/posts/create/",
            {
                "title": "Through the form",
                "content": "The selected tag should persist.",
                "tags": [self.tag.pk],
            },
        )

        post = Post.objects.get(title="Through the form")
        self.assertRedirects(response, f"/posts/{post.pk}/")
        self.assertEqual(post.author, self.author)
        self.assertEqual(list(post.tags.all()), [self.tag])

    def test_tag_detail_lists_associated_posts(self):
        post = Post.objects.create(
            author=self.author,
            title="Tagged post",
            content="Content",
        )
        post.tags.add(self.tag)

        response = self.client.get(f"/tags/{self.tag.pk}/")

        self.assertContains(response, "Tagged post")
