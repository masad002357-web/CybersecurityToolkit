import whois


def get_whois_info(domain):
    try:
        info = whois.whois(domain)

        result = ""

        result += f"Domain Name : {info.domain_name}\n"
        result += f"Registrar : {info.registrar}\n"
        result += f"Creation Date : {info.creation_date}\n"
        result += f"Expiry Date : {info.expiration_date}\n"
        result += f"Name Servers : {info.name_servers}\n"

        return result

    except Exception as e:
        return f"Error: {e}"
