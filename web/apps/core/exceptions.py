class ContentError(Exception):
    """
    Something in `content/` is invalid. Holds every problem found, each message
    naming its file, so an author can fix them all in one pass.
    """

    def __init__(self, problems):
        if isinstance(problems, str):
            problems = [problems]
        self.problems = tuple(problems)
        super().__init__("\n".join(self.problems))
