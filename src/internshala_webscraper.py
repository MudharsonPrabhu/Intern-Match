
import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
import re
from urllib.parse import urljoin, urlparse
import os

class InternshalaWebScraper:
    """
    Web scraper specifically designed for Internshala.com
    Extracts internship data from multiple categories and locations
    """

    def __init__(self):
        self.base_url = "https://internshala.com"
        self.session = requests.Session()
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        }
        self.session.headers.update(self.headers)

        # Categories to scrape
        self.categories = [
            'data-science', 'machine-learning', 'web-development', 'mobile-app-development',
            'software-development', 'artificial-intelligence', 'digital-marketing',
            'content-writing', 'graphic-design', 'business-analytics', 'finance',
            'human-resources', 'marketing', 'sales', 'operations', 'consulting',
            'research', 'social-media-marketing', 'ui-ux-design', 'product-management'
        ]

        # Indian cities for location filtering
        self.locations = [
            'bangalore', 'mumbai', 'delhi', 'pune', 'hyderabad', 'chennai',
            'kolkata', 'gurgaon', 'noida', 'ahmedabad', 'jaipur', 'kochi',
            'indore', 'bhopal', 'chandigarh', 'coimbatore', 'lucknow', 'nagpur'
        ]

    def add_delay(self, min_delay=2, max_delay=5):
        """Add random delay to avoid rate limiting"""
        delay = random.uniform(min_delay, max_delay)
        time.sleep(delay)

    def clean_text(self, text):
        """Clean and normalize text data"""
        if not text:
            return ""
        text = re.sub(r'\s+', ' ', text.strip())
        text = re.sub(r'[^a-zA-Z0-9\s\-\.,₹]', '', text)
        return text

    def extract_skills(self, description):
        """Extract skills from job description using keyword matching"""
        skills_keywords = [
            'python', 'java', 'javascript', 'react', 'angular', 'node.js', 'django',
            'flask', 'sql', 'mysql', 'postgresql', 'mongodb', 'aws', 'azure', 'gcp',
            'docker', 'kubernetes', 'git', 'html', 'css', 'bootstrap', 'jquery',
            'machine learning', 'deep learning', 'tensorflow', 'pytorch', 'scikit-learn',
            'pandas', 'numpy', 'matplotlib', 'seaborn', 'tableau', 'power bi',
            'excel', 'powerpoint', 'photoshop', 'illustrator', 'figma', 'sketch',
            'c++', 'c#', '.net', 'php', 'ruby', 'go', 'kotlin', 'swift', 'flutter',
            'react native', 'unity', 'unreal engine', 'blender', 'autocad'
        ]

        found_skills = []
        description_lower = description.lower()

        for skill in skills_keywords:
            if skill.lower() in description_lower:
                found_skills.append(skill.title())

        return ', '.join(found_skills) if found_skills else 'Not specified'

    def categorize_sector(self, title, description, company):
        """Automatically categorize internship sector"""
        content = f"{title} {description} {company}".lower()

        sectors = {
            'Technology': ['software', 'developer', 'programming', 'coding', 'tech', 'it', 'web', 'app', 'ai', 'ml', 'data'],
            'Marketing': ['marketing', 'digital marketing', 'social media', 'seo', 'content', 'brand', 'campaign'],
            'Design': ['design', 'ui', 'ux', 'graphic', 'visual', 'creative', 'photoshop', 'illustrator'],
            'Finance': ['finance', 'accounting', 'investment', 'banking', 'financial', 'analyst', 'audit'],
            'Business Development': ['business', 'sales', 'bd', 'client', 'partnership', 'growth', 'strategy'],
            'Operations': ['operations', 'logistics', 'supply chain', 'project management', 'process'],
            'Human Resources': ['hr', 'human resources', 'recruitment', 'talent', 'people', 'hiring'],
            'Research': ['research', 'analysis', 'analyst', 'market research', 'survey', 'data analysis'],
            'Content': ['content', 'writing', 'copywriting', 'blog', 'article', 'editorial', 'journalism'],
            'Consulting': ['consulting', 'consultant', 'advisory', 'strategy', 'transformation']
        }

        for sector, keywords in sectors.items():
            if any(keyword in content for keyword in keywords):
                return sector

        return 'Others'

    def scrape_internship_page(self, url, max_retries=3):
        """Scrape a single internship page"""
        for attempt in range(max_retries):
            try:
                response = self.session.get(url, timeout=10)
                response.raise_for_status()

                soup = BeautifulSoup(response.content, 'html.parser')
                internships = []

                # Find internship containers
                internship_cards = soup.find_all('div', class_=re.compile('internship_meta'))
                if not internship_cards:
                    internship_cards = soup.find_all('div', {'data-internship-id': True})

                for card in internship_cards:
                    try:
                        internship_data = self.extract_internship_details(card)
                        if internship_data:
                            internships.append(internship_data)
                    except Exception as e:
                        print(f"Error extracting internship: {e}")
                        continue

                return internships

            except Exception as e:
                print(f"Attempt {attempt + 1} failed for {url}: {e}")
                if attempt < max_retries - 1:
                    self.add_delay(5, 10)

        return []

    def extract_internship_details(self, card):
        """Extract detailed internship information from card"""
        try:
            # Title
            title_elem = card.find('h3') or card.find('h4') or card.find('a', href=re.compile('/internship/'))
            title = self.clean_text(title_elem.get_text()) if title_elem else 'Not specified'

            # Company
            company_elem = card.find('a', href=re.compile('/company/')) or card.find('p', class_=re.compile('company'))
            company = self.clean_text(company_elem.get_text()) if company_elem else 'Not specified'

            # Enhanced Location extraction
            location = self.extract_location_details(card)

            # Duration
            duration_elem = card.find('span', string=re.compile('month|week')) or card.find('div', class_=re.compile('duration'))
            duration = self.clean_text(duration_elem.get_text()) if duration_elem else 'Not specified'

            # Enhanced Stipend extraction
            stipend = self.extract_stipend_details(card)

            # Application link
            link_elem = card.find('a', href=re.compile('/internship/'))
            application_link = urljoin(self.base_url, link_elem.get('href')) if link_elem else 'Not available'

            # Extract description (if available)
            desc_elem = card.find('div', class_=re.compile('internship_other_details')) or card.find('p')
            description = self.clean_text(desc_elem.get_text()) if desc_elem else f"{title} internship at {company}"

            # Extract skills and categorize
            skills = self.extract_skills(description)
            sector = self.categorize_sector(title, description, company)

            # Extract additional details
            start_date = self.extract_start_date(card)
            apply_by = self.extract_apply_by_date(card)
            work_type = self.extract_work_type(card)
            experience_level = self.extract_experience_level(card)

            return {
                'title': title,
                'company': company,
                'location': location,
                'duration': duration,
                'stipend': stipend,
                'skills_required': skills,
                'description': description,
                'sector': sector,
                'application_link': application_link,
                'start_date': start_date,
                'apply_by': apply_by,
                'work_type': work_type,
                'experience_level': experience_level,
                'source': 'Internshala'
            }

        except Exception as e:
            print(f"Error extracting internship details: {e}")
            return None

    def extract_location_details(self, card):
        """Enhanced location extraction with better parsing"""
        try:
            # Try multiple selectors for location
            location_selectors = [
                'a[href*="/internships/"]',
                'span[class*="location"]',
                'div[class*="location"]',
                'p[class*="location"]',
                'span[class*="city"]',
                'div[class*="city"]'
            ]
            
            location = 'Work from Home'  # Default
            
            for selector in location_selectors:
                location_elem = card.select_one(selector)
                if location_elem:
                    location_text = self.clean_text(location_elem.get_text())
                    if location_text and location_text.lower() not in ['location', 'city', '']:
                        location = location_text
                        break
            
            # Clean and standardize location
            location = self.standardize_location(location)
            return location
            
        except Exception as e:
            print(f"Error extracting location: {e}")
            return 'Work from Home'

    def extract_stipend_details(self, card):
        """Enhanced stipend extraction with better parsing"""
        try:
            # Try multiple selectors for stipend
            stipend_selectors = [
                'span[class*="stipend"]',
                'span[class*="salary"]',
                'div[class*="stipend"]',
                'p[class*="stipend"]',
                'span:contains("₹")',
                'span:contains("Unpaid")',
                'span:contains("Performance")'
            ]
            
            stipend = 'Not disclosed'
            
            for selector in stipend_selectors:
                stipend_elem = card.select_one(selector)
                if stipend_elem:
                    stipend_text = self.clean_text(stipend_elem.get_text())
                    if stipend_text and any(keyword in stipend_text.lower() for keyword in ['₹', 'unpaid', 'performance', 'stipend']):
                        stipend = stipend_text
                        break
            
            # Standardize stipend format
            stipend = self.standardize_stipend(stipend)
            return stipend
            
        except Exception as e:
            print(f"Error extracting stipend: {e}")
            return 'Not disclosed'

    def extract_start_date(self, card):
        """Extract internship start date"""
        try:
            date_elem = card.find('span', string=re.compile('start|begin|commence'))
            if date_elem:
                return self.clean_text(date_elem.get_text())
            
            # Look for date patterns
            date_pattern = re.compile(r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b|\b\w+\s+\d{1,2},?\s+\d{4}\b')
            text_content = card.get_text()
            date_match = date_pattern.search(text_content)
            
            return date_match.group() if date_match else 'Not specified'
            
        except Exception as e:
            return 'Not specified'

    def extract_apply_by_date(self, card):
        """Extract application deadline"""
        try:
            deadline_elem = card.find('span', string=re.compile('apply|deadline|last date'))
            if deadline_elem:
                return self.clean_text(deadline_elem.get_text())
            
            # Look for deadline patterns
            deadline_pattern = re.compile(r'apply by|deadline|last date|closes on', re.IGNORECASE)
            text_content = card.get_text()
            
            if deadline_pattern.search(text_content):
                # Extract the date after the deadline keyword
                lines = text_content.split('\n')
                for line in lines:
                    if deadline_pattern.search(line):
                        return self.clean_text(line)
            
            return 'Not specified'
            
        except Exception as e:
            return 'Not specified'

    def extract_work_type(self, card):
        """Extract work type (Remote, On-site, Hybrid)"""
        try:
            text_content = card.get_text().lower()
            
            if 'work from home' in text_content or 'remote' in text_content:
                return 'Work from Home'
            elif 'hybrid' in text_content:
                return 'Hybrid'
            elif 'on-site' in text_content or 'office' in text_content:
                return 'On-site'
            else:
                return 'Not specified'
                
        except Exception as e:
            return 'Not specified'

    def extract_experience_level(self, card):
        """Extract required experience level"""
        try:
            text_content = card.get_text().lower()
            
            if any(keyword in text_content for keyword in ['fresher', 'no experience', 'entry level', 'beginner']):
                return 'Fresher'
            elif any(keyword in text_content for keyword in ['1-2 years', '2-3 years', 'some experience']):
                return '1-2 years'
            elif any(keyword in text_content for keyword in ['3+ years', 'experienced', 'senior']):
                return '3+ years'
            else:
                return 'Not specified'
                
        except Exception as e:
            return 'Not specified'

    def standardize_location(self, location):
        """Standardize location names"""
        location_mapping = {
            'bangalore': 'Bangalore',
            'bengaluru': 'Bangalore',
            'mumbai': 'Mumbai',
            'delhi': 'Delhi',
            'new delhi': 'Delhi',
            'pune': 'Pune',
            'hyderabad': 'Hyderabad',
            'chennai': 'Chennai',
            'madras': 'Chennai',
            'kolkata': 'Kolkata',
            'calcutta': 'Kolkata',
            'gurgaon': 'Gurgaon',
            'gurugram': 'Gurgaon',
            'noida': 'Noida',
            'ahmedabad': 'Ahmedabad',
            'jaipur': 'Jaipur',
            'kochi': 'Kochi',
            'cochin': 'Kochi',
            'indore': 'Indore',
            'bhopal': 'Bhopal',
            'chandigarh': 'Chandigarh',
            'coimbatore': 'Coimbatore',
            'lucknow': 'Lucknow',
            'nagpur': 'Nagpur'
        }
        
        location_lower = location.lower().strip()
        return location_mapping.get(location_lower, location.title())

    def standardize_stipend(self, stipend):
        """Standardize stipend format"""
        try:
            stipend_lower = stipend.lower()
            
            if 'unpaid' in stipend_lower:
                return 'Unpaid'
            elif 'performance' in stipend_lower:
                return 'Performance Based'
            elif 'competitive' in stipend_lower:
                return 'Competitive stipend'
            else:
                # Return the original stipend text to preserve full information
                return stipend
            
        except Exception as e:
            return stipend

    def scrape_category(self, category, max_pages=3):
        """Scrape internships from a specific category"""
        print(f"Scraping category: {category}")
        all_internships = []

        for page in range(1, max_pages + 1):
            try:
                url = f"{self.base_url}/internships/{category}-internship/page-{page}/"
                print(f"Scraping page {page} for {category}...")

                internships = self.scrape_internship_page(url)
                all_internships.extend(internships)

                self.add_delay()

            except Exception as e:
                print(f"Error scraping page {page} of {category}: {e}")
                continue

        print(f"Found {len(all_internships)} internships in {category}")
        return all_internships

    def scrape_category_with_location(self, category, location, max_pages=2):
        """Scrape internships from a specific category and location"""
        print(f"Scraping {category} internships in {location}")
        all_internships = []

        for page in range(1, max_pages + 1):
            try:
                # Try different URL patterns for location-based scraping
                url_patterns = [
                    f"{self.base_url}/internships/{category}-internship-in-{location}/page-{page}/",
                    f"{self.base_url}/internships/{category}-internship/{location}/page-{page}/",
                    f"{self.base_url}/internships/{category}-internship/page-{page}/?location={location}"
                ]
                
                for url in url_patterns:
                    print(f"Trying URL: {url}")
                    internships = self.scrape_internship_page(url)
                    if internships:
                        all_internships.extend(internships)
                        break
                    self.add_delay(1, 2)

                self.add_delay()

            except Exception as e:
                print(f"Error scraping page {page} of {category} in {location}: {e}")
                continue

        print(f"Found {len(all_internships)} internships in {category} for {location}")
        return all_internships

    def scrape_all_categories_with_locations(self, max_pages_per_category=2):
        """Scrape internships from all categories and major locations"""
        all_internships = []
        
        # Major Indian cities for location-specific scraping
        major_locations = ['bangalore', 'mumbai', 'delhi', 'pune', 'hyderabad', 'chennai']
        
        print(f"Starting comprehensive scraping of {len(self.categories)} categories across {len(major_locations)} locations...")

        for i, category in enumerate(self.categories, 1):
            print(f"\nProgress: {i}/{len(self.categories)} - {category}")
            
            try:
                # First, scrape general category (no location filter)
                category_internships = self.scrape_category(category, max_pages_per_category)
                all_internships.extend(category_internships)
                
                # Then scrape for major locations
                for location in major_locations:
                    try:
                        location_internships = self.scrape_category_with_location(category, location, 1)
                        all_internships.extend(location_internships)
                        self.add_delay(2, 4)  # Longer delay for location-specific requests
                    except Exception as e:
                        print(f"Error scraping {category} in {location}: {e}")
                        continue

                # Longer delay between categories
                self.add_delay(5, 10)

            except Exception as e:
                print(f"Error scraping category {category}: {e}")
                continue

        return all_internships

    def save_to_csv(self, internships, filename='data/internshala_internships_dataset.csv'):
        """Save scraped data to CSV file"""
        if not internships:
            print("No internships to save!")
            return

        df = pd.DataFrame(internships)

        # Remove duplicates based on title and company
        df_unique = df.drop_duplicates(subset=['title', 'company'], keep='first')

        # Save to CSV
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        df_unique.to_csv(filename, index=False)

        print(f"Saved {len(df_unique)} unique internships to {filename}")
        print(f"Removed {len(df) - len(df_unique)} duplicates")

        # Print summary statistics
        print("\n=== SCRAPING SUMMARY ===")
        print(f"Total internships scraped: {len(df_unique)}")
        print(f"Top 5 companies by number of internships:")
        print(df_unique['company'].value_counts().head())
        print(f"\nTop 5 sectors:")
        print(df_unique['sector'].value_counts().head())
        print(f"\nTop 5 locations:")
        print(df_unique['location'].value_counts().head())

        return df_unique

def main():
    """Main execution function"""
    scraper = InternshalaWebScraper()

    print("🚀 Starting Enhanced Internshala Internship Scraper")
    print("=" * 60)
    print("📊 Features:")
    print("  • Enhanced location extraction")
    print("  • Detailed stipend parsing")
    print("  • Work type detection (Remote/On-site/Hybrid)")
    print("  • Experience level extraction")
    print("  • Start date and deadline detection")
    print("  • Location-specific scraping")
    print("=" * 60)

    # Use enhanced scraping method
    internships = scraper.scrape_all_categories_with_locations(max_pages_per_category=2)

    if internships:
        # Save to CSV
        df = scraper.save_to_csv(internships)
        print("\n✅ Enhanced scraping completed successfully!")
        print(f"📈 Total internships collected: {len(df)}")
        
        # Print enhanced statistics
        print("\n=== ENHANCED SCRAPING SUMMARY ===")
        print(f"Total internships scraped: {len(df)}")
        
        print(f"\n📍 Top 10 locations:")
        print(df['location'].value_counts().head(10))
        
        print(f"\n🏢 Top 10 companies:")
        print(df['company'].value_counts().head(10))
        
        print(f"\n🏭 Top 10 sectors:")
        print(df['sector'].value_counts().head(10))
        
        print(f"\n💼 Work type distribution:")
        print(df['work_type'].value_counts())
        
        print(f"\n🎯 Experience level distribution:")
        print(df['experience_level'].value_counts())
        
        print(f"\n💰 Stipend distribution:")
        print(df['stipend'].value_counts().head(10))
        
        return df
    else:
        print("\n❌ No internships were scraped!")
        return None

if __name__ == "__main__":
    main()
