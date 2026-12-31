
from uuid import uuid4


def generate_random_name(prefix="", size:int=5):
    """
    This function will genearte random name to be used to test entity creation
    """

    return prefix+str(uuid4())[:size]
