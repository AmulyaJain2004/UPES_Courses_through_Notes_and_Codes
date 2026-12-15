"""Values every template can use as `{{ site.name }}`, `{{ site.repository_url }}`, ..."""

from dataclasses import dataclass

from django.conf import settings


@dataclass(frozen=True)
class SiteIdentity:
    name: str
    full_name: str
    description: str
    repository_url: str

    @classmethod
    def from_settings(cls) -> "SiteIdentity":
        return cls(
            name=settings.SITE_NAME,
            full_name=settings.SITE_FULL_NAME,
            description=settings.SITE_DESCRIPTION,
            repository_url=settings.SOURCE_REPOSITORY_URL,
        )


def site_identity(request):
    return {"site": SiteIdentity.from_settings()}
