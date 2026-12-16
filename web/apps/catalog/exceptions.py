from apps.core.exceptions import ContentError


class CatalogError(ContentError):
    """The catalog YAML is invalid. The message names the file and the problem."""
