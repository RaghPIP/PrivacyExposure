import requests

BASE_URL = "https://api.xposedornot.com/v1"
LEAK_LOOKUP_BASE = "https://leak-lookup.com/api/search"
LEAK_LOOKUP_KEY = "bb15e0da80781e51e4495d51173c4406"

class APIClient:
    """API client wrapper for your existing functions"""
    
    def check_breach(self, email):
        """Main method expected by scoring.py"""
        breaches = check_email_breach(email)
        return {'breaches': breaches}
    
    def check_phone(self, phone):
        return check_phone_breach(phone)
    
    def check_username(self, username):
        return check_username_breach(username)

def check_email_breach(email):
    url = f"{BASE_URL}/check-email/{email}"
    try:
        response = requests.get(url, timeout = 15)
        response.raise_for_status()
        data = response.json()
        
        # The API returns breaches as a list of breach names
        breaches = data.get("breaches", [])
        if breaches and len(breaches) > 0:
            # Convert breach names to breach objects with more details
            breach_objects = []
            for breach_name in breaches[0]:  # breaches is nested: [["breach1", "breach2"]]
                breach_objects.append({
                    "Name": breach_name,
                    "BreachDate": "Unknown",  # API doesn't provide dates
                    "DataClasses": ["Email addresses", "Passwords", "Usernames"],  # Common data types
                    "IsVerified": True,
                    "Description": f"Data breach from {breach_name}"
                })
            return breach_objects
        else:
            return []
    except requests.RequestException as e:
        print(f"[XON API] Error checking email breach: {e}")
        return []
def get_email_breach_analytics(email):
    """
    Optional: Get analytics for a breached email.
    """
    url = f"{BASE_URL}/breach-analytics?email={email}"
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"[XON API] Error getting analytics: {e}")
        return {}
def check_phone_breach(phone):
    payload = {"key": LEAK_LOOKUP_KEY, "type": "phone", "query": phone}
    try:
        response = requests.post(LEAK_LOOKUP_BASE, data=payload, timeout=5)
        response.raise_for_status()
        data = response.json()
        return data 
    except requests.RequestException as e:
        print(f"[Leak-Lookup API] Error: {e}")
        return {}
def check_username_breach(username):
    payload = {"key": LEAK_LOOKUP_KEY, "type": "username", "query": username}
    try:
        response = requests.post(LEAK_LOOKUP_BASE, data=payload, timeout=5)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as e:
        print(f"[Leak-Lookup API] Error: {e}")
        return {}

# Example test (you can delete this block in production)
if __name__ == "__main__":
    email = "ragotmaragavendar@gmail.com"
    phone = "9944689759"
    username = "ragghu__24"

    print(f"Breaches for {email}: {check_email_breach(email)}")
    print(f"Analytics for {email}: {get_email_breach_analytics(email)}")
    print(f"Phone check {phone}: {check_phone_breach(phone)}")
    print(f"Username check {username}: {check_username_breach(username)}")