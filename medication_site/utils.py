"""Общие примеси для классовых представлений проекта."""
from copy import deepcopy


class DataMixin:
    """Единые заголовки, размер страницы и дополнительный контекст."""

    title_page = None
    paginate_by = 10
    extra_context = {}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Не изменяем общий словарь класса при создании экземпляров CBV.
        self.extra_context = deepcopy(self.extra_context)
        if self.title_page:
            self.extra_context["title"] = self.title_page

    def get_mixin_context(self, context, **kwargs):
        if self.title_page:
            context["title"] = self.title_page
        context.update(kwargs)
        return context
