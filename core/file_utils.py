def load_prompt(path: str) -> str:
    """
    Loads text definition content containing prompt constraints from the local disk.

    Args:
        path (str): Relative string URI to the `.txt` prompt block.

    Returns:
        str: Raw prompt characters.
    """
    with open(path, "r", encoding="utf-8") as f:
        return f.read()
