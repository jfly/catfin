import os
from typing import Callable

import click
import truststore
from jellyfin_api_client import AuthenticatedClient
from jellyfin_api_client.api.items import get_items
from jellyfin_api_client.api.user import get_users
from jellyfin_api_client.api.user_views import get_user_views
from jellyfin_api_client.models.base_item_dto_query_result import BaseItemDtoQueryResult
from jellyfin_api_client.models.image_type import ImageType

# Trust the system CA store.
truststore.inject_into_ssl()


def group_by[K, V](vs: list[V], key: Callable[[V], K]) -> dict[K, list[V]]:
    grouped: dict[K, list[V]] = {}

    for v in vs:
        k = key(v)
        if k not in grouped:
            grouped[k] = []

        grouped[k].append(v)

    return grouped


def unique_group_by[K, V](vs: list[V], key: Callable[[V], K]) -> dict[K, V]:
    grouped: dict[K, V] = {}

    for v in vs:
        k = key(v)
        assert k not in grouped, f"Duplicate key: {k!r}"
        grouped[k] = v

    return grouped


@click.command()
def main():
    client = AuthenticatedClient(
        base_url="https://jellyfin.m",
        # https://gist.github.com/nielsvanvelzen/ea047d9028f676185832e51ffaf12a6f#the-jellyfin-authorization-scheme
        prefix="",
        token=f'MediaBrowser Token="{os.environ["JELLYFIN_API_KEY"]}"',
    )
    resp = get_users.sync_detailed(client=client)
    assert resp.status_code == 200
    assert isinstance(resp.parsed, list)
    users: list[get_users.UserDto] = resp.parsed
    user_by_name = unique_group_by(users, lambda user: user.name)

    user = user_by_name["manman"]
    print(f"Chose user: {user.id} {user.name}")

    resp = get_user_views.sync_detailed(client=client, user_id=user.id)
    assert resp.status_code == 200
    assert isinstance(resp.parsed, BaseItemDtoQueryResult)
    user_views = resp.parsed
    assert isinstance(user_views.items, list)
    view_items_by_name = unique_group_by(user_views.items, lambda view: view.name)

    movies_item = view_items_by_name["Movies"]
    # <<< shows_item = view_items_by_name["Shows"]

    resp = get_items.sync_detailed(
        client=client,
        parent_id=movies_item.id,
        recursive=True,
    )
    assert resp.status_code == 200
    assert isinstance(resp.parsed, BaseItemDtoQueryResult)
    movies = resp.parsed.items
    assert isinstance(movies, list)
    for movie in movies:
        print(movie.name)
        if movie.image_tags:
            primary_id = movie.image_tags.additional_properties[ImageType.PRIMARY]
            print(
                f"{client._base_url}/Items/{movie.id}/Images/Primary?fillHeight=500&fillWidth=500&quality=96&tag={primary_id}"
            )
        breakpoint()  # <<<
