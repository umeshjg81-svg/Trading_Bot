"""Debug Fed & RBI scrapers to see raw HTML/errors"""

import requests
from bs4 import BeautifulSoup
from datetime import date

print("\n" + "="*60)
print("🔧 SCRAPER DEBUG")
print("="*60)

# Test FED
print("\n1️⃣  Testing FED website...")
try:
    url = "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"
    headers = {"User-Agent": "Mozilla/5.0"}
    
    print(f"   URL: {url}")
    print(f"   Headers: {headers}")
    
    resp = requests.get(url, headers=headers, timeout=10)
    print(f"   Status: {resp.status_code}")
    
    if resp.status_code == 200:
        soup = BeautifulSoup(resp.text, "html.parser")
        text = soup.get_text(" ", strip=True)
        
        # Show snippet
        snippet = text[:500]
        print(f"   Content preview (first 500 chars):")
        print(f"   {snippet}")
        
        # Search for year patterns
        year_2026 = text.count("2026")
        print(f"   '2026' mentions: {year_2026}")
        
except Exception as e:
    print(f"   ❌ Error: {e}")

print("\n" + "-"*60)

# Test RBI
print("\n2️⃣  Testing RBI website...")
try:
    url = "https://www.rbi.org.in/scripts/MPC.aspx"
    headers = {"User-Agent": "Mozilla/5.0"}
    
    print(f"   URL: {url}")
    print(f"   Headers: {headers}")
    
    resp = requests.get(url, headers=headers, timeout=10)
    print(f"   Status: {resp.status_code}")
    
    if resp.status_code == 200:
        soup = BeautifulSoup(resp.text, "html.parser")
        text = soup.get_text(" ", strip=True)
        
        # Show snippet
        snippet = text[:500]
        print(f"   Content preview (first 500 chars):")
        print(f"   {snippet}")
        
        # Search for year patterns
        year_2026 = text.count("2026")
        print(f"   '2026' mentions: {year_2026}")
        
except Exception as e:
    print(f"   ❌ Error: {e}")

print("\n" + "="*60 + "\n")
