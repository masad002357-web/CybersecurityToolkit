import dns.resolver

def get_dns_info(domain):
    try:
        result = ""

        result += "A Records\n"
        result += "-----------------\n"

        for answer in dns.resolver.resolve(domain, "A"):
            result += str(answer) + "\n"

        result += "\nMX Records\n"
        result += "-----------------\n"

        for answer in dns.resolver.resolve(domain, "MX"):
            result += str(answer.exchange) + "\n"

        return result

    except Exception as e:
        return f"Error : {e}"
