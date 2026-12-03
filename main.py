from typing import Tuple
import requests
import time
import re
import argparse
from dataclasses import dataclass


def validate_url(url_: str) -> str:
    pattern = r"https?://[^\s/:?#]+(?::\d{1,5})?(?:[/?#][^\s]*)?"
    if not bool(re.fullmatch(pattern, url_)):
        raise argparse.ArgumentTypeError("Invalid URL")
    return url_


parser = argparse.ArgumentParser(prog="request_metrics")
parser.add_argument('-u', '--url', metavar='URL', required=True, type=validate_url)


REQUEST_COUNT = 10


@dataclass
class GeneralMetrics:
    size: int = 0
    time: float = 0.0



def get_request_metrics(url_: str) -> Tuple[float, int]:
    start = time.time()
    response = requests.get(url_, timeout=30)
    response.raise_for_status()
    end = time.time()
    return end - start, len(response.content)


def main() -> None:
    try:
        url_ = parser.parse_args().url
        general_metrics = GeneralMetrics()
        for _ in range(REQUEST_COUNT):
            response_time, response_size = get_request_metrics(url_)
            general_metrics.time += response_time
            general_metrics.size += response_size
        average_time = general_metrics.time / REQUEST_COUNT
        download_speed = general_metrics.size * 8 / general_metrics.time / 1_000_000
        print(
            f"Average request time: {average_time} s",
            f"Data size: {general_metrics.size} bytes",
            f"Download speed: {download_speed} Mb/s",
            sep="\n"
        )

    except requests.exceptions.Timeout:
        print("Request timed out")

    except requests.exceptions.ConnectionError:
        print("Connection failed")

    except requests.exceptions.HTTPError as error:
        print(f"HTTP error: {error}")

    except requests.exceptions.RequestException as error:
        print(f"Request failed: {error}")


if __name__ == '__main__':
    main()
