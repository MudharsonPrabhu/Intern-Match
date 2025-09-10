"""
Resume Parser Module
Extracts skills, experience, education, and other relevant information from resume files
"""

import re
import os
import pandas as pd
from typing import Dict, List, Optional, Tuple
import logging

# Try to import optional dependencies
try:
    import PyPDF2
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ResumeParser:
    """
    Advanced resume parser that extracts key information from various file formats
    """
    
    def __init__(self):
        self.skills_database = self._load_skills_database()
        self.education_keywords = [
            'education', 'academic', 'qualification', 'degree', 'bachelor', 'master', 
            'phd', 'diploma', 'certificate', 'university', 'college', 'institute'
        ]
        self.experience_keywords = [
            'experience', 'work', 'employment', 'career', 'professional', 'internship',
            'project', 'achievement', 'responsibility', 'role', 'position'
        ]
        
    def _load_skills_database(self) -> List[str]:
        """Load comprehensive skills database"""
        return [
            # Programming Languages
            'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'c', 'go', 'rust',
            'php', 'ruby', 'swift', 'kotlin', 'scala', 'r', 'matlab', 'perl', 'shell',
            'bash', 'powershell', 'sql', 'html', 'css', 'xml', 'yaml', 'json',
            
            # Web Technologies
            'react', 'angular', 'vue', 'node.js', 'express', 'django', 'flask', 'fastapi',
            'spring', 'laravel', 'symfony', 'rails', 'asp.net', 'jquery', 'bootstrap',
            'tailwind', 'sass', 'less', 'webpack', 'babel', 'npm', 'yarn',
            
            # Data Science & ML
            'machine learning', 'deep learning', 'artificial intelligence', 'ai', 'ml',
            'data science', 'data analysis', 'statistics', 'pandas', 'numpy', 'scikit-learn',
            'tensorflow', 'pytorch', 'keras', 'opencv', 'matplotlib', 'seaborn', 'plotly',
            'jupyter', 'anaconda', 'spark', 'hadoop', 'kafka', 'elasticsearch',
            
            # Databases
            'mysql', 'postgresql', 'mongodb', 'redis', 'sqlite', 'oracle', 'sql server',
            'cassandra', 'dynamodb', 'neo4j', 'influxdb', 'elasticsearch',
            
            # Cloud & DevOps
            'aws', 'azure', 'gcp', 'google cloud', 'docker', 'kubernetes', 'jenkins',
            'git', 'github', 'gitlab', 'bitbucket', 'ci/cd', 'terraform', 'ansible',
            'linux', 'ubuntu', 'centos', 'windows server', 'nginx', 'apache',
            
            # Mobile Development
            'android', 'ios', 'react native', 'flutter', 'xamarin', 'ionic', 'cordova',
            'swift', 'kotlin', 'objective-c', 'java',
            
            # Design & UI/UX
            'ui/ux', 'user interface', 'user experience', 'figma', 'sketch', 'adobe xd',
            'photoshop', 'illustrator', 'indesign', 'canva', 'wireframing', 'prototyping',
            
            # Business & Soft Skills
            'project management', 'agile', 'scrum', 'kanban', 'leadership', 'communication',
            'teamwork', 'problem solving', 'analytical thinking', 'time management',
            'presentation', 'public speaking', 'negotiation', 'customer service',
            
            # Tools & Software
            'excel', 'powerpoint', 'word', 'outlook', 'slack', 'teams', 'zoom',
            'trello', 'asana', 'jira', 'confluence', 'notion', 'airtable',
            
            # Domain Knowledge
            'finance', 'banking', 'healthcare', 'e-commerce', 'retail', 'manufacturing',
            'logistics', 'supply chain', 'marketing', 'sales', 'hr', 'recruitment',
            'cybersecurity', 'blockchain', 'cryptocurrency', 'fintech', 'edtech'
        ]
    
    def extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file using multiple methods"""
        text = ""
        
        # Try pdfplumber first (better for complex layouts)
        if PDFPLUMBER_AVAILABLE:
            try:
                with pdfplumber.open(file_path) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
                if text.strip():
                    return text
            except Exception as e:
                logger.warning(f"pdfplumber failed: {e}")
        
        # Fallback to PyPDF2
        if PDF_AVAILABLE:
            try:
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        text += page.extract_text() + "\n"
            except Exception as e:
                logger.warning(f"PyPDF2 failed: {e}")
        
        return text.strip()
    
    def extract_text_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX file"""
        if not DOCX_AVAILABLE:
            raise ImportError("python-docx not available. Install with: pip install python-docx")
        
        try:
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting text from DOCX: {e}")
            return ""
    
    def extract_text_from_txt(self, file_path: str) -> str:
        """Extract text from TXT file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read().strip()
        except Exception as e:
            logger.error(f"Error reading TXT file: {e}")
            return ""
    
    def extract_text(self, file_path: str) -> str:
        """Extract text from various file formats"""
        file_extension = os.path.splitext(file_path)[1].lower()
        
        if file_extension == '.pdf':
            return self.extract_text_from_pdf(file_path)
        elif file_extension == '.docx':
            return self.extract_text_from_docx(file_path)
        elif file_extension == '.txt':
            return self.extract_text_from_txt(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_extension}")
    
    def extract_skills(self, text: str) -> List[str]:
        """Extract skills from resume text"""
        text_lower = text.lower()
        found_skills = []
        
        for skill in self.skills_database:
            # Check for exact matches and variations
            skill_patterns = [
                skill,
                skill.replace(' ', '-'),
                skill.replace(' ', '_'),
                skill.replace('/', ' / '),
                skill.replace('&', 'and')
            ]
            
            for pattern in skill_patterns:
                if re.search(r'\b' + re.escape(pattern) + r'\b', text_lower):
                    found_skills.append(skill.title())
                    break
        
        # Remove duplicates and sort
        return sorted(list(set(found_skills)))
    
    def extract_education(self, text: str) -> List[Dict[str, str]]:
        """Extract education information"""
        education = []
        lines = text.split('\n')
        
        in_education_section = False
        current_education = {}
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Check if we're entering education section
            if any(keyword in line.lower() for keyword in self.education_keywords):
                in_education_section = True
                if current_education:
                    education.append(current_education)
                current_education = {}
                continue
            
            # Check if we're leaving education section
            if in_education_section and any(keyword in line.lower() for keyword in self.experience_keywords):
                in_education_section = False
                if current_education:
                    education.append(current_education)
                current_education = {}
                continue
            
            if in_education_section:
                # Extract degree information
                degree_patterns = [
                    r'(bachelor|master|phd|doctorate|diploma|certificate|b\.?a\.?|b\.?s\.?|m\.?a\.?|m\.?s\.?|m\.?b\.?a\.?|m\.?b\.?s\.?)',
                    r'(computer science|engineering|business|management|mathematics|physics|chemistry|biology|economics|finance|marketing)',
                    r'(university|college|institute|school)'
                ]
                
                for pattern in degree_patterns:
                    if re.search(pattern, line.lower()):
                        if 'degree' not in current_education:
                            current_education['degree'] = line
                        elif 'institution' not in current_education:
                            current_education['institution'] = line
                        break
        
        if current_education:
            education.append(current_education)
        
        return education
    
    def extract_experience(self, text: str) -> List[Dict[str, str]]:
        """Extract work experience information"""
        experience = []
        lines = text.split('\n')
        
        in_experience_section = False
        current_experience = {}
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check if we're entering experience section
            if any(keyword in line.lower() for keyword in self.experience_keywords):
                in_experience_section = True
                if current_experience:
                    experience.append(current_experience)
                current_experience = {}
                continue
            
            if in_experience_section:
                # Extract company and position information
                if 'company' not in current_experience and len(line) > 3:
                    # Look for company names (usually in caps or title case)
                    if line.isupper() or line.istitle():
                        current_experience['company'] = line
                elif 'position' not in current_experience and len(line) > 5:
                    # Look for job titles
                    if any(word in line.lower() for word in ['developer', 'engineer', 'analyst', 'manager', 'intern', 'assistant']):
                        current_experience['position'] = line
        
        if current_experience:
            experience.append(current_experience)
        
        return experience
    
    def extract_contact_info(self, text: str) -> Dict[str, str]:
        """Extract contact information"""
        contact = {}
        
        # Email
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        email_match = re.search(email_pattern, text)
        if email_match:
            contact['email'] = email_match.group()
        
        # Phone number
        phone_patterns = [
            r'\+?[\d\s\-\(\)]{10,}',
            r'\(\d{3}\)\s?\d{3}-\d{4}',
            r'\d{3}-\d{3}-\d{4}'
        ]
        
        for pattern in phone_patterns:
            phone_match = re.search(pattern, text)
            if phone_match:
                contact['phone'] = phone_match.group().strip()
                break
        
        # LinkedIn
        linkedin_pattern = r'linkedin\.com/in/[\w\-]+'
        linkedin_match = re.search(linkedin_pattern, text.lower())
        if linkedin_match:
            contact['linkedin'] = 'https://' + linkedin_match.group()
        
        return contact
    
    def parse_resume(self, file_path: str) -> Dict[str, any]:
        """Main method to parse resume and extract all information"""
        try:
            # Extract text
            text = self.extract_text(file_path)
            if not text:
                return {'error': 'Could not extract text from file'}
            
            # Extract different components
            skills = self.extract_skills(text)
            education = self.extract_education(text)
            experience = self.extract_experience(text)
            contact = self.extract_contact_info(text)
            
            # Calculate experience level
            experience_level = self._calculate_experience_level(experience, text)
            
            # Extract location preference if mentioned
            location_preference = self._extract_location_preference(text)
            
            return {
                'success': True,
                'skills': skills,
                'education': education,
                'experience': experience,
                'contact': contact,
                'experience_level': experience_level,
                'location_preference': location_preference,
                'raw_text': text[:1000] + '...' if len(text) > 1000 else text  # Truncate for display
            }
            
        except Exception as e:
            logger.error(f"Error parsing resume: {e}")
            return {'error': str(e)}
    
    def _calculate_experience_level(self, experience: List[Dict], text: str) -> str:
        """Calculate experience level based on content"""
        text_lower = text.lower()
        
        # Check for senior-level keywords
        senior_keywords = ['senior', 'lead', 'principal', 'architect', 'director', 'manager', 'head']
        if any(keyword in text_lower for keyword in senior_keywords):
            return 'Senior'
        
        # Check for mid-level keywords
        mid_keywords = ['mid-level', 'experienced', 'specialist', 'coordinator']
        if any(keyword in text_lower for keyword in mid_keywords):
            return 'Mid-level'
        
        # Check for entry-level or internship keywords
        entry_keywords = ['intern', 'internship', 'entry-level', 'junior', 'trainee', 'fresh graduate']
        if any(keyword in text_lower for keyword in entry_keywords):
            return 'Entry-level'
        
        # Default based on experience length
        if len(experience) > 3:
            return 'Mid-level'
        elif len(experience) > 0:
            return 'Entry-level'
        else:
            return 'Student'
    
    def _extract_location_preference(self, text: str) -> str:
        """Extract location preference from resume"""
        text_lower = text.lower()
        
        # Common Indian cities
        cities = [
            'bangalore', 'mumbai', 'delhi', 'hyderabad', 'chennai', 'pune', 'kolkata',
            'gurgaon', 'noida', 'ahmedabad', 'jaipur', 'lucknow', 'kanpur', 'nagpur',
            'indore', 'thane', 'bhopal', 'visakhapatnam', 'pimpri', 'patna', 'vadodara',
            'ludhiana', 'agra', 'nashik', 'faridabad', 'meerut', 'rajkot', 'kalyan',
            'vasai', 'varanasi', 'srinagar', 'aurangabad', 'navi mumbai', 'solapur',
            'vijayawada', 'kolhapur', 'amritsar', 'nashik', 'sangli', 'ranchi', 'gwalior',
            'jabalpur', 'coimbatore', 'chandigarh', 'tiruchirappalli', 'madurai', 'mysore',
            'bhubaneswar', 'kochi', 'bhavnagar', 'salem', 'warangal', 'guntur', 'bhiwandi',
            'amravati', 'nanded', 'kolhapur', 'sangli', 'malegaon', 'ulhasnagar', 'jalgaon',
            'akola', 'latur', 'ahmednagar', 'chandrapur', 'parbhani', 'ichalkaranji',
            'jalna', 'ambarnath', 'bhusawal', 'panvel', 'badlapur', 'beed', 'yavatmal',
            'kamptee', 'gondia', 'chikhli', 'shirpur', 'nandurbar', 'dhule', 'barshi',
            'achalpur', 'osmanabad', 'nandurbar', 'wardha', 'udgir', 'aurangabad',
            'amalner', 'akot', 'sasvad', 'wadgaon road', 'hinganghat'
        ]
        
        for city in cities:
            if city in text_lower:
                return city.title()
        
        # Check for remote work preference
        if any(keyword in text_lower for keyword in ['remote', 'work from home', 'wfh', 'anywhere']):
            return 'Work from Home'
        
        return ''

def main():
    """Test the resume parser"""
    parser = ResumeParser()
    
    # Test with a sample resume (you would provide an actual file path)
    print("Resume Parser Test")
    print("=" * 50)
    
    # Example usage
    sample_text = """
    John Doe
    Software Engineer
    john.doe@email.com
    +1-234-567-8900
    
    EDUCATION
    Bachelor of Science in Computer Science
    University of Technology, 2020
    
    EXPERIENCE
    Software Developer
    Tech Company Inc., 2020-2023
    - Developed web applications using Python and React
    - Worked with databases including MySQL and MongoDB
    - Implemented machine learning models using scikit-learn
    
    SKILLS
    Python, JavaScript, React, Node.js, Machine Learning, Data Science, SQL, Git
    """
    
    # Test skill extraction
    skills = parser.extract_skills(sample_text)
    print(f"Extracted Skills: {skills}")
    
    # Test education extraction
    education = parser.extract_education(sample_text)
    print(f"Extracted Education: {education}")
    
    # Test experience extraction
    experience = parser.extract_experience(sample_text)
    print(f"Extracted Experience: {experience}")
    
    # Test contact extraction
    contact = parser.extract_contact_info(sample_text)
    print(f"Extracted Contact: {contact}")

if __name__ == "__main__":
    main()
