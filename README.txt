# Currency Converter

A command-line currency converter built with Python using the Frankfurter API.

The program allows users to search for currencies by either currency name or ISO code, retrieve current exchange rates, and convert amounts between supported currencies.

This project was built as a Python learning project with an emphasis on API usage, input validation, error handling, retry systems, and writing cleaner modular code.

# Features

- Search currencies using either:
  - Currency name
  - ISO currency code
- Handles partial currency searches
- Displays multiple matching currencies when necessary
- Prevents conversion between the same currency
- Retrieves live exchange-rate data from the Frankfurter API
- Converts user-entered amounts between currencies
- Formats API dates into a readable format
- Allows multiple conversions without restarting the application
- Handles invalid user input
- Handles missing currency information
- Handles network failures and request timeouts
- Handles HTTP errors
- Handles invalid JSON responses
- Allows users to retry failed API requests
- Validates that returned exchange rates are usable before performing a conversion
