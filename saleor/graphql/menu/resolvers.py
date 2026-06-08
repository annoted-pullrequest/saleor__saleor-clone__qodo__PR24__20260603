from django.db.models import Count, Max, Q

from ...menu import models
from ..core.context import (
    ChannelContext,
    ChannelQsContext,
    get_database_connection_name,
)
from ..core.utils import from_global_id_or_error
from ..core.validators import validate_one_of_args_is_in_query
from .filters import filter_menu_summary
from .types import Menu


def resolve_menu(info, channel, menu_id=None, name=None, slug=None):
    validate_one_of_args_is_in_query("id", menu_id, "name", name, "slug", slug)
    menu = None
    if menu_id:
        _, id = from_global_id_or_error(menu_id, Menu)
        menu = (
            models.Menu.objects.using(get_database_connection_name(info.context))
            .filter(id=id)
            .first()
        )
    if name:
        menu = (
            models.Menu.objects.using(get_database_connection_name(info.context))
            .filter(name=name)
            .first()
        )
    if slug:
        menu = (
            models.Menu.objects.using(get_database_connection_name(info.context))
            .filter(slug=slug)
            .first()
        )
    return ChannelContext(node=menu, channel_slug=channel) if menu else None


def resolve_menus(info, channel):
    return ChannelQsContext(
        qs=models.Menu.objects.using(get_database_connection_name(info.context)).all(),
        channel_slug=channel,
    )


def resolve_menu_item(info, id, channel):
    menu_item = (
        models.MenuItem.objects.using(get_database_connection_name(info.context))
        .filter(pk=id)
        .first()
    )
    return ChannelContext(node=menu_item, channel_slug=channel) if menu_item else None


def resolve_menu_items(info):
    return models.MenuItem.objects.using(
        get_database_connection_name(info.context)
    ).all()


def resolve_menu_summary(info, channel, filter=None):
    qs = models.Menu.objects.using(get_database_connection_name(info.context)).all()
    if channel:
        qs = qs.filter(items__collection__channel_listings__channel__slug=channel)

    qs = filter_menu_summary(qs, filter)
    totals = qs.aggregate(
        total_count=Count("id"),
        item_count=Count("items"),
        root_item_count=Count("items", filter=Q(items__level=0)),
        linked_item_count=Count(
            "items",
            filter=Q(items__url__isnull=False)
            | Q(items__category_id__isnull=False)
            | Q(items__collection_id__isnull=False)
            | Q(items__page_id__isnull=False),
        ),
        max_level=Max("items__level"),
    )

    return {
        "total_count": totals["total_count"] or 0,
        "item_count": totals["item_count"] or 0,
        "root_item_count": totals["root_item_count"] or 0,
        "linked_item_count": totals["linked_item_count"] or 0,
        "max_level": totals["max_level"] or 0,
        "channel_slug": channel,
    }
