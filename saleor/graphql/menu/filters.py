import django_filters
import graphene
from django.db.models import Q

from ...menu.models import Menu, MenuItem
from ..core.descriptions import ADDED_IN_322
from ..core.filters import (
    FilterInputObjectType,
    ListObjectTypeFilter,
    MetadataFilterBase,
)
from ..core.types import BaseInputObjectType
from ..utils.filters import filter_slug_list
from .enums import MenuSummaryScope


def filter_menu_search(qs, _, value):
    return qs.filter(Q(name__ilike=value) | Q(slug__ilike=value))


def filter_menu_slug(qs, _, value):
    return qs.filter(slug__in=value)


def filter_menu_item_search(qs, _, value):
    return qs.filter(name__ilike=value)


class MenuFilter(MetadataFilterBase):
    search = django_filters.CharFilter(method=filter_menu_search)
    slug = ListObjectTypeFilter(input_class=graphene.String, method=filter_menu_slug)
    slugs = ListObjectTypeFilter(input_class=graphene.String, method=filter_slug_list)

    class Meta:
        model = Menu
        fields = ["search", "slug"]


class MenuItemFilter(MetadataFilterBase):
    search = django_filters.CharFilter(method=filter_menu_item_search)

    class Meta:
        model = MenuItem
        fields = ["search"]


class MenuSummaryFilterInput(BaseInputObjectType):
    search = graphene.String(description="Search menus by name or slug." + ADDED_IN_322)
    include_empty = graphene.Boolean(
        description="Include menus without any items." + ADDED_IN_322
    )
    max_level = graphene.Int(
        description="Only include items up to this menu tree level." + ADDED_IN_322
    )
    scope = MenuSummaryScope(
        description="Controls which menu items are counted." + ADDED_IN_322
    )

    class Meta:
        doc_category = "Menu"


def filter_menu_summary(qs, filter_data):
    if not filter_data:
        return qs

    if search := filter_data.get("search"):
        qs = qs.filter(Q(name__icontains=search) | Q(slug__icontains=search))

    if filter_data.get("include_empty") is False:
        qs = qs.filter(items__isnull=False)

    if max_level := filter_data.get("max_level"):
        qs = qs.filter(items__level__lte=max_level)

    if filter_data.get("scope") == MenuSummaryScope.LINKED:
        qs = qs.filter(
            Q(items__url__isnull=False)
            | Q(items__category_id__isnull=False)
            | Q(items__collection_id__isnull=False)
            | Q(items__page_id__isnull=False)
        )

    return qs


class MenuFilterInput(FilterInputObjectType):
    class Meta:
        filterset_class = MenuFilter


class MenuItemFilterInput(FilterInputObjectType):
    class Meta:
        filterset_class = MenuItemFilter
