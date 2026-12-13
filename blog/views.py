from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, render
from django.template.response import TemplateResponse

from .models import Post


def view_post(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    return render(request, "blog/post.html", {"post": post})


"""class Posts(ListView):
    model = Post
    paginate_by = 10
    context_object_name = "posts"
    template_name = "blog/index.html"
    ordering = "-published_date"

    def get_queryset(self):
        return Post.objects.filter(is_pinned=False).order_by(self.ordering)"""


def posts(request):
    all_posts = Post.objects.all()
    pinned = [post for post in all_posts if post.pinned]
    unpinned = [post for post in all_posts if not post.pinned]
    paginator = Paginator(unpinned, 10)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    if request.htmx:
        return TemplateResponse(request, "blog/posts.html", {"page_obj": page_obj,"pinned":pinned})
    else:
        return TemplateResponse(request, "blog/index.html", {"page_obj": page_obj,"pinned":pinned})
