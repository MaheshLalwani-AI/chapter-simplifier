import time


def retry_operation(
    operation,
    retries: int = 3,
    delay: int = 2,
):
    """
    Retry wrapper for unreliable AI operations.
    """

    last_error = None

    for attempt in range(retries):

        try:
            return operation()

        except Exception as error:

            last_error = error

            if attempt < retries - 1:
                time.sleep(delay)

    raise last_error