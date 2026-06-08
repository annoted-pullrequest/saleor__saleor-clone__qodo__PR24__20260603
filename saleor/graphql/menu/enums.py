import graphene


class MenuSummaryScope(graphene.Enum):
    ALL = "all"
    LINKED = "linked"

    @property
    def description(self):
        if self == MenuSummaryScope.ALL:
            return "Include all menu items in the summary."
        if self == MenuSummaryScope.LINKED:
            return "Include only menu items with a linked object or URL."
        raise ValueError(f"Unsupported enum value: {self.value}")


class NavigationType(graphene.Enum):
    MAIN = "main"
    SECONDARY = "secondary"

    @property
    def description(self):
        if self == NavigationType.MAIN:
            return "Main storefront navigation."
        if self == NavigationType.SECONDARY:
            return "Secondary storefront navigation."
        raise ValueError(f"Unsupported enum value: {self.value}")
