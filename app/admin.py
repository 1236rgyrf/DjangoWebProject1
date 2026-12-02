from django.contrib import admin

from .models import Comment


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("post", "author", "date")
    list_filter = ("date",)
    search_fields = ("text", "author__username", "post__title")
    readonly_fields = ("date",)
