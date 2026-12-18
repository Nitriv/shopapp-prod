from django.views.generic import ListView, DetailView
from .models import Article


class ArticleListView(ListView):
    model = Article
    template_name = "blogapp/article_list.html"
    context_object_name = "articles"

    def get_queryset(self):
        return (
            Article.objects
            .select_related("author", "category")
            .prefetch_related("tags")
            .defer("content")
        )

class ArticleDetailView(DetailView):
    model = Article
    template_name = "blogapp/article_detail.html"
    context_object_name = "article"