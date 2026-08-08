import requests
from requests import RequestException
from requests import get
from datetime import datetime

def menu_option_restrictor(n):
    while True:
        try:
            int_check = int(input("Enter Choice: "))
            while int_check not in range(1,n+1):
                int_check = int(input("Invalid Choice, Pick a corresponding number from the menu: "))
            return int_check
        except ValueError:
            print("Invalid Character Type")

def get_currency_name(phrase, iso_data):
    while True:
        search = input(f"Enter currency to {phrase} (ex. USD): ").lower()
        search = search.replace(" ","")
        if search == "":
            print("Invalid input. Please enter a valid currency name or ISO code.")
            continue

        currencies = []
        for currency_name in iso_data:
            currency_name_nospace = currency_name.get("name", "Currency Name unavailable").replace(" ","").lower()
            currency_iso_code_nospace = currency_name.get("iso_code", "Currency Iso code unavailable").replace(" ","").lower()
            if search in currency_name_nospace or search in currency_iso_code_nospace:
                currencies.append({
                                    "currency": currency_name.get("name", "Currency Name unavailable"),
                                    "iso_code": currency_name.get("iso_code", "Currency Iso code unavailable")
                                 })
        if len(currencies) == 0:
            print("Currency not found. Please try again.")
            continue
        elif len(currencies) > 1:
            print("Multiple currencies found. Please choose one.")
            for currency_list_count, item in enumerate(currencies, start = 1):
                print(f"{currency_list_count}. {item['currency']} ({item['iso_code']})")
            print("Enter the number of the currency you want to choose: ")
            user_choice = menu_option_restrictor(len(currencies))
            if currencies[user_choice-1]["iso_code"] == "Currency Iso code unavailable":
                return False
            else :
                return currencies[user_choice-1]["iso_code"].upper()
        else:
            if currencies[0]["iso_code"] == "Currency Iso code unavailable":
                return False
            else:
                return currencies[0]["iso_code"].upper()


def number_restrictor(custom_message):
    while True:
        try:
            number = float(input(custom_message))
            if number <= 0:
                print("Invalid input. Please enter a number larger than zero.")
                continue
            return number
        except ValueError:
            print("Invalid input. Please enter a valid number.")

def date_converter(date):
    if date is None:
       return "Date Unavailable"

    dt = datetime.strptime(date,"%Y-%m-%d")

    suffixes = {
        1: "st",
        2: "nd",
        3: "rd"
     }
    if dt.day%100 in (11,12,13):
        suffix = "th"
    else:
        suffix = suffixes.get(dt.day%10, "th")

    return(f"{dt.strftime("%A")}, " 
           f"{dt.day}{suffix} of "
           f"{dt.strftime("%B")} {dt.year} ")


def yes_no_option_restrictor(phrase):
    yes_no_check = input(f"{phrase}Type Yes or No: ").strip().lower()
    print()
    while yes_no_check not in ("yes","no"):
        yes_no_check = input("Invalid Choice, Type Yes or No: ").strip().lower()
        print()
    return yes_no_check

def duplicate_currency_check(data):
    base_currency = get_currency_name("Convert From",data)
    target_currency = get_currency_name("Convert To",data)
    while base_currency == target_currency:
        print()
        print("Base currency and target currency cannot be the same. Please choose different currencies.")
        print()
        print("What would you like to modify?")
        print()
        print("1. Modify Base Currency")
        print("2. Modify Target Currency")
        print("3. Modify Both Currencies")
        print("4. Exit")
        print()
        user_input1 = menu_option_restrictor(4)
        if user_input1 == 1:
            base_currency = get_currency_name("Convert From",data)
        elif user_input1 == 2:
            target_currency = get_currency_name("Convert To",data)
        elif user_input1 == 3:
            base_currency = get_currency_name("Convert From",data)
            target_currency = get_currency_name("Convert To",data)
        else:
            print("Thank you for using the currency converter. Goodbye!")
            return None
    return base_currency, target_currency

def handle_http_errors(response):
        http_errors = {
        400: "Bad Request",
        401: "Unauthorized",
        403: "Forbidden",
        404: "Not Found",
        405: "Method Not Allowed",
        408: "Request Timeout",
        422: "Unprocessable Content",
        429: "Too Many Requests"
    }  
        
        if response.status_code == 200:
            return True

        elif response.status_code in http_errors:
            print(f" Error {response.status_code}: {http_errors[response.status_code]}")

        elif 500 <= response.status_code < 600:
            print("Server Error. Please try again later.")
        
        else:
            print(f"Unexpected HTTP error: {response.status_code}")
        return False

def make_request(url):
        try:
            response = get(url, timeout=10)
            return response
        except RequestException as e:
            print(f"A Network error occurred while fetching the currency data: {e}")
            return None

def retry_failed_data(url,response_data,mode,phrase):
    if response_data is None:
        retry_exit = yes_no_option_restrictor(f"Do you want to retry {phrase} data? ")
        if retry_exit == "no":
            print("Thank you for using the currency converter. Goodbye!")
            exit()
        else:
            while response_data is None:
                response_data = make_request(url)
                if mode == "json":
                    if response_data is not None and handle_http_errors(response_data):
                        response_data = parse_json(response_data)
                    else:
                        response_data = None
                if response_data is None:
                    retry_exit = yes_no_option_restrictor(f"Failed to {phrase} data. Do you want to retry again? ")
                    if retry_exit == "no":
                        exit()
    return response_data

def parse_json(response):
    try:
        data = response.json()
        return data
    except requests.exceptions.JSONDecodeError:
        print("Failed to parse JSON response.")
        return None

def fetch_currency_data(url):
        while True:
            currency_response = make_request(url)
            currency_response = retry_failed_data(url,currency_response,"network","fetching the currency")
            currency_check = handle_http_errors(currency_response)

            if not currency_check:
                if yes_no_option_restrictor("Do you want to retry fetching the currency data? ") == "no":
                    print("Thank you for using the currency converter. Goodbye!")
                    return False
                continue

            currency_data = parse_json(currency_response)
            currency_data = retry_failed_data(url,currency_data,"json","parsing the JSON")
            rate=currency_data.get("rate", "Conversion rate temporarily unavailable")

            if rate == "Conversion rate temporarily unavailable":
                if yes_no_option_restrictor(f"{rate}, Do you want to retry? ") == "no":
                    print("Thank you for using the currency converter. Goodbye!")
                    return False
                else:
                    continue

            if not isinstance(rate,(int,float)):
                continue
            return currency_data


iso_url = "https://api.frankfurter.dev/v2/currencies"
iso_response = make_request(iso_url)
iso_response = retry_failed_data(iso_url,iso_response,"network","fetching the currency")
iso_check = handle_http_errors(iso_response)
iso_data = None

while True:
    if iso_data is None:
        if iso_check:
            iso_data = parse_json(iso_response)
            iso_data = retry_failed_data(iso_url,iso_data,"json","parsing the JSON")
        else:
            retry_exit =  yes_no_option_restrictor("Do you want to retry fetching the currency data? ")
            if retry_exit == "no":
                break
            else:
                iso_response = make_request(iso_url)
                iso_response = retry_failed_data(iso_url,iso_response,"network","fetching the currency")
                iso_check   = handle_http_errors(iso_response)
                continue
    currencies  = duplicate_currency_check(iso_data)
    if  currencies is None:
        break
    base_currency, target_currency = currencies
    if not base_currency or not target_currency:
        user_choice=yes_no_option_restrictor("One or more currency iso codes are unavailable! would you like to search again? ")
        if user_choice == "yes":
            continue
        else:
            break

    url = (f"https://api.frankfurter.dev/v2/rate/{base_currency}/{target_currency}")
    currency_data=fetch_currency_data(url)
    if not currency_data:
        break
    print(date_converter(currency_data.get("date")))
    rate=currency_data['rate']
    print(f"Today's exchange rate is: 1 {base_currency} = {rate:.6f} {target_currency}")
    user_input = number_restrictor(f"Enter the amount in {base_currency}: ")
    converted_amount = user_input * rate
    print(f"{user_input:.2f} {base_currency} is equal to {converted_amount:.2f} {target_currency}")
    if yes_no_option_restrictor("Do you want to perform another conversion?") == "no":
        print("Thank you for using the currency converter. Goodbye!")
        break

    