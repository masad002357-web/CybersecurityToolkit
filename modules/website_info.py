import requests
import time


def get_website_info(url):

    try:

        start = time.time()

        response = requests.get(url, timeout=5)

        end = time.time()

        response_time = round(end - start, 3)

        result = ""

        result += f"Status Code : {response.status_code}\n"

        result += f"Server : {response.headers.get('Server')}\n"

        result += f"Content-Type : {response.headers.get('Content-Type')}\n"

        result += f"Response Time : {response_time} Seconds\n"

        return result

    except Exception as e:

        return f"Error : {e}"
