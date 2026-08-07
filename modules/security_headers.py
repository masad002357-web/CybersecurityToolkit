import requests

def check_security_headers(url):

    try:

        response = requests.get(url, timeout=5)

        headers = response.headers

        security_headers = [
            "Content-Security-Policy",
            "Strict-Transport-Security",
            "X-Frame-Options",
            "X-Content-Type-Options",
            "Referrer-Policy"
        ]

        result = ""

        for header in security_headers:

            if header in headers:
                result += f"✅ {header}\n"
            else:
                result += f"❌ {header} (Missing)\n"

        return result

    except Exception as e:

        return f"Error : {e}"
