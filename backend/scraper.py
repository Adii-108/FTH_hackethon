import requests
import re
from bs4 import BeautifulSoup
import google.generativeai as genai
import json
API_KEY="AQ.Ab8RN6LxqkUQa7K4O2Q4jATa5f_D0S6IOYc5W79GDKPjnnWt6g"
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel("gemini-2.5-flash")

# def scrape_website(url):
#     try:
#         response = requests.get(
#             url,
#             timeout=10,
#             headers={
#                 "User-Agent": "Mozilla/5.0"
#             }
#         )

#         html = response.text

#         soup = BeautifulSoup(html, "html.parser")

#         return soup

#     except Exception as e:
#         print("Error:", e)
#         return None

    
def get_title(soup):

    if soup.title:
        return soup.title.text.strip()

    return ""

def get_text(soup):

    text = soup.get_text(
        separator=" ",
        strip=True
    )

    return text



def extract_emails(text):

    emails = re.findall(
        r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}',
        text
    )

    return list(set(emails))

def extract_phones(text):

    phones = re.findall(
        r'\+?\d[\d\s\-]{8,}',
        text
    )

    return list(set(phones))


def scrape_website(url):

    try:

        response = requests.get(
            url,
            timeout=10,
            headers={
                "User-Agent": "Mozilla/5.0"
            }
        )

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        title = (
            soup.title.text.strip()
            if soup.title
            else ""
        )

        text = soup.get_text(
            separator=" ",
            strip=True
        )

        emails = extract_emails(text)

        phones = extract_phones(text)

        return {
            "title": title,
            "text": text[:5000],
            "emails": emails,
            "phones": phones
        }

    except Exception as e:

        print("Error:", e)

        return {
            "title": "",
            "text": "",
            "emails": [],
            "phones": []
        }


API_KEY = "AQ.Ab8RN6LxqkUQa7K4O2Q4jATa5f_D0S6IOYc5W79GDKPjnnWt6g"


def enrich_company(url: str) -> dict:
    """
    Input: Company URL
    Output: Structured company profile (STRICT FORMAT)
    """

    # TODO: Implement
    data = scrape_website(url)

    title = data["title"]
    text = data["text"]
    emails = data["emails"]
    phones = data["phones"]

    prompt = f"""
    Analyze this company website.

    URL: {url}

    Title: {title}

    Content: {text}

    Return ONLY valid JSON:

    {{
      "website_name":"",
      "company_name":"",
      "address":"",
      "mobile_number":"",
      "mail":[],
      "core_service":"",
      "target_customer":"",
      "probable_pain_point":"",
      "outreach_opener":""
    }}
    """

    response = model.generate_content(prompt)

    result = response.text

    result = result.replace("```json", "")
    result = result.replace("```", "")

    result = json.loads(result)

    if emails:
        result["mail"] = emails

    if phones:
        result["mobile_number"] = phones[0]

    return result


