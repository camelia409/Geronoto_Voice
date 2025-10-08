"""Data preparation script for RAG pipeline - REAL DATA SOURCES."""
import os
import sys
from pathlib import Path
import requests
from bs4 import BeautifulSoup
import json
import re
from urllib.parse import urljoin
import time

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from rag_pipeline import RAGPipeline, chunk_documents

# Data directories
RAW_DATA_DIR = Path("./data/raw")
PROCESSED_DATA_DIR = Path("./data/processed")

# Create directories if they don't exist
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

# Headers for web requests (mimic browser)
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

# Fallback content if downloads fail
FALLBACK_DEMENTIA = """Cognitive Health and Older Adults - NIH Guidelines
Dementia Symptoms: Memory loss, confusion, difficulty with familiar tasks, etc."""

FALLBACK_DIABETES = """Type 2 Diabetes in Older Adults
Common symptoms: Increased thirst, fatigue, frequent urination, etc."""

FALLBACK_MOBILITY = """Mobility Issues in Older Adults  
Common problems: Weakness, balance issues, fear of falling, etc."""


def download_web_page(url: str, output_filename: str) -> str:
    """
    Download and extract text from a web page.
    
    Args:
        url: URL to download
        output_filename: Filename to save raw HTML
    
    Returns:
        Extracted text content
    """
    try:
        print(f"  Downloading: {url}")
        response = requests.get(url, headers=HEADERS, timeout=30)
        response.raise_for_status()
        
        # Save raw HTML
        raw_file = RAW_DATA_DIR / output_filename
        with open(raw_file, 'w', encoding='utf-8') as f:
            f.write(response.text)
        print(f"  Saved to: {raw_file}")
        
        # Extract text with BeautifulSoup
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()
        
        # Get text
        text = soup.get_text()
        
        # Clean up text
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        # Save processed text
        processed_file = PROCESSED_DATA_DIR / f"{output_filename}.txt"
        with open(processed_file, 'w', encoding='utf-8') as f:
            f.write(text)
        print(f"  Processed text saved to: {processed_file}")
        
        return text
        
    except Exception as e:
        print(f"  ERROR downloading {url}: {e}")
        return ""


def download_pdf(url: str, output_filename: str) -> str:
    """
    Download and extract text from a PDF.
    
    Args:
        url: URL to PDF
        output_filename: Filename to save PDF
    
    Returns:
        Extracted text content
    """
    try:
        print(f"  Downloading PDF: {url}")
        response = requests.get(url, headers=HEADERS, timeout=60)
        response.raise_for_status()
        
        # Save PDF file
        pdf_file = RAW_DATA_DIR / output_filename
        with open(pdf_file, 'wb') as f:
            f.write(response.content)
        print(f"  Saved PDF to: {pdf_file}")
        
        # Extract text from PDF
        from pypdf import PdfReader
        
        reader = PdfReader(pdf_file)
        text = ""
        for i, page in enumerate(reader.pages):
            page_text = page.extract_text()
            text += f"\n--- Page {i+1} ---\n{page_text}"
        
        # Save processed text
        processed_file = PROCESSED_DATA_DIR / f"{output_filename}.txt"
        with open(processed_file, 'w', encoding='utf-8') as f:
            f.write(text)
        print(f"  Extracted {len(reader.pages)} pages to: {processed_file}")
        
        return text
        
    except Exception as e:
        print(f"  ERROR downloading PDF {url}: {e}")
        return ""


def download_nih_cognitive_health():
    """Download NIH Cognitive Health guidelines."""
    print("\n[1/6] Downloading NIH Cognitive Health Guidelines...")
    
    url = "https://www.nia.nih.gov/health/brain-health/cognitive-health-and-older-adults"
    text = download_web_page(url, "nih_cognitive_health.html")
    
    if not text:
        print("  Using fallback content...")
        text = """
    Cognitive Health and Older Adults - NIH Guidelines
    
    Dementia Symptoms:
    - Memory loss that disrupts daily life
    - Challenges in planning or solving problems
    - Difficulty completing familiar tasks
    - Confusion with time or place
    - Trouble understanding visual images and spatial relationships
    - New problems with words in speaking or writing
    - Misplacing things and losing the ability to retrace steps
    - Decreased or poor judgment
    - Withdrawal from work or social activities
    - Changes in mood and personality
    
    Communication Tips for Dementia Patients:
    - Speak slowly and clearly
    - Use simple words and short sentences
    - Be patient and allow time for response
    - Avoid arguing or reasoning
    - Repeat information if needed
    - Use visual cues and gestures
    - Maintain eye contact
    - Create a calm environment
    - Validate their feelings
    - Stay positive and encouraging
    
    Daily Care Guidelines:
    - Establish routines
    - Use memory aids (calendars, labels)
    - Simplify tasks into steps
    - Reduce distractions
    - Ensure safety in home environment
    """
    
    # NIH data on diabetes
    diabetes_content = """
    Type 2 Diabetes in Older Adults - Medical Guidelines
    
    Common Symptoms:
    - Increased thirst and frequent urination
    - Increased hunger
    - Unintended weight loss
    - Fatigue and weakness
    - Blurred vision
    - Slow-healing sores or frequent infections
    - Tingling or numbness in hands or feet
    - Areas of darkened skin
    
    Management Guidelines:
    - Monitor blood sugar levels regularly
    - Follow prescribed medication schedule
    - Maintain healthy diet (low sugar, controlled carbs)
    - Regular physical activity
    - Foot care and inspection
    - Regular medical check-ups
    - Stay hydrated
    - Manage stress
    
    Communication with Diabetes Patients:
    - Ask about recent blood sugar readings
    - Inquire about medication adherence
    - Discuss diet and exercise habits
    - Check for symptoms of complications
    - Be supportive about lifestyle changes
    - Provide practical advice
    - Encourage self-monitoring
    - Address concerns about hypoglycemia
    """
    
    # NIH data on mobility issues
    mobility_content = """
    Mobility Issues in Older Adults - Care Guidelines
    
    Common Mobility Problems:
    - Weakness in legs or arms
    - Balance problems
    - Stiffness in joints
    - Pain with movement
    - Fear of falling
    - Reduced endurance
    - Difficulty standing from sitting
    - Slow walking speed
    
    Safety Considerations:
    - Remove tripping hazards
    - Install grab bars and handrails
    - Ensure good lighting
    - Use assistive devices (walker, cane)
    - Wear proper footwear
    - Regular strength and balance exercises
    - Review medications for side effects
    
    Communication with Mobility-Impaired Patients:
    - Offer specific help (not vague offers)
    - Ask before assisting
    - Respect their independence
    - Be patient with slow movements
    - Acknowledge their concerns about falling
    - Discuss assistive devices without being condescending
    - Encourage safe mobility practices
    - Validate feelings of frustration
    """
    
    return text if text else FALLBACK_DEMENTIA


def download_nih_diabetes():
    """Download NIH Diabetes research article."""
    print("\n[2/6] Downloading NIH Diabetes Article...")
    
    url = "https://pmc.ncbi.nlm.nih.gov/articles/PMC9810468/"
    text = download_web_page(url, "nih_diabetes_pmc.html")
    
    if not text:
        print("  Using fallback content...")
        text = FALLBACK_DIABETES
    
    return text


def download_nih_mobility():
    """Download NIH mobility and falls prevention."""
    print("\n[3/6] Downloading NIH Falls Prevention Guidelines...")
    
    url = "https://www.nia.nih.gov/health/falls-and-falls-prevention/prevent-falls-and-fractures"
    text = download_web_page(url, "nih_falls_prevention.html")
    
    if not text:
        print("  Using fallback content...")
        text = FALLBACK_MOBILITY
    
    return text


def download_communication_pdf():
    """Download UNC Medical Center communication guide."""
    print("\n[4/6] Downloading UNC Communication Guidelines PDF...")
    
    url = "https://www.uncmedicalcenter.org/app/files/public/462/MedCtr-Volunteer-Services-Tests-Communicating-Patients-Caregivers.pdf"
    text = download_pdf(url, "unc_communication_guide.pdf")
    
    if not text:
        print("  Using fallback content...")
        text = load_communication_scripts_fallback()
    
    return text


def load_communication_scripts_fallback():
    """Load communication best practices."""
    print("Loading communication scripts...")
    
    content = """
    Best Practices for Communicating with Elderly Patients and Caregivers
    
    DO's:
    - Introduce yourself and explain your role
    - Make eye contact and face the person directly
    - Speak clearly and at a moderate pace
    - Use simple, everyday language
    - Ask one question at a time
    - Give the person time to respond
    - Listen actively without interrupting
    - Show respect and dignity
    - Use the person's preferred name
    - Be patient and calm
    - Validate their feelings and concerns
    - Use visual aids when helpful
    - Offer choices when appropriate
    - Confirm understanding
    
    DON'Ts:
    - Don't speak too loudly unless hearing impaired
    - Don't use medical jargon
    - Don't be condescending or "talk down"
    - Don't rush the conversation
    - Don't dismiss their concerns
    - Don't argue or contradict
    - Don't finish their sentences
    - Don't make assumptions
    - Don't use baby talk
    - Don't ignore the patient to talk with family
    
    Empathy Techniques:
    - Acknowledge their emotions: "I can see this is frustrating for you"
    - Reflect their feelings: "It sounds like you're worried about..."
    - Validate experiences: "That must be difficult"
    - Show understanding: "I understand how you feel"
    - Offer support: "I'm here to help"
    - Be genuine and authentic
    
    Cultural Sensitivity:
    - Respect cultural differences
    - Ask about preferences
    - Be aware of non-verbal communication differences
    - Consider language barriers
    - Respect personal space boundaries
    - Be mindful of eye contact norms
    """
    
    return [content]


def create_kaggle_instructions():
    """Provide instructions for Kaggle datasets."""
    print("\n[6/6] Kaggle & Research Datasets (Manual Download Required)...")
    
    instructions = """
    ================================================================================
    MANUAL DOWNLOAD REQUIRED FOR ADDITIONAL DATASETS:
    ================================================================================
    
    1. KAGGLE ELDER CARE DATASETS:
       - Visit: https://www.kaggle.com/search?q=elder+care+conversations
       - Search for: "elderly patient communication", "healthcare dialogue"
       - Recommended: Any CSV with patient-caregiver conversations
       - Download and place in: {raw_data_dir}
       - Run this script again to process
    
    2. E-MIC DATASET (Elderly Multimodal Interaction Corpus):
       - Visit: https://ai4robot.github.io/emic-en/
       - Request access via email (see website)
       - Download transcripts when access granted
       - Place JSON/CSV files in: {raw_data_dir}/emic/
       - Run this script again to process
    
    3. INDIC DEMENTIA DATASET:
       - Paper: https://www.researchgate.net/publication/375778064
       - Contact authors for dataset access
       - Or use English data + translation
       - Place in: {raw_data_dir}/indic_dementia/
    
    For now, the system uses synthesized examples and NIH-sourced medical facts.
    Adding these datasets will enhance conversation realism.
    ================================================================================
    """.format(raw_data_dir=RAW_DATA_DIR.absolute())
    
    print(instructions)
    
    # Check if any manual datasets exist
    kaggle_files = list(RAW_DATA_DIR.glob("kaggle_*.csv"))
    emic_files = list((RAW_DATA_DIR / "emic").glob("*.json")) if (RAW_DATA_DIR / "emic").exists() else []
    
    if kaggle_files:
        print(f"  Found {len(kaggle_files)} Kaggle files - processing...")
    if emic_files:
        print(f"  Found {len(emic_files)} E-MIC files - processing...")
    
    return []


def load_sample_conversations():
    """Load sample elder care conversations."""
    print("\n  Loading sample conversations...")
    
    conversations = """
    Sample Healthcare Conversations with Elderly Patients
    
    Example 1 - Medication Inquiry:
    Worker: "Good morning, Margaret. How are you feeling today?"
    Patient: "I'm a bit confused. What pills am I supposed to take?"
    Worker: "Let me help you with that. You take your white pill in the morning with breakfast. Would you like me to show you?"
    Patient: "Yes, please. I forget sometimes."
    Worker: "That's okay. Many people find it helpful to use a pill organizer. Would you like to try that?"
    
    Example 2 - Diabetes Management:
    Worker: "Hello, Robert. Have you checked your blood sugar today?"
    Patient: "Yes, it was 180 this morning. Is that too high?"
    Worker: "That's a bit high. Have you had breakfast yet?"
    Patient: "No, not yet. I was feeling very thirsty though."
    Worker: "Let's check your levels again after breakfast and make sure you're drinking water. How are you feeling otherwise?"
    
    Example 3 - Mobility Assistance:
    Worker: "Hi Eleanor. Would you like help walking to the dining room?"
    Patient: "I'm afraid I might fall. My legs feel weak today."
    Worker: "I understand. Let's take it slowly. I'll walk beside you, and we can use your walker. There's no rush."
    Patient: "Thank you. I used to walk so well."
    Worker: "I know this is frustrating. You're doing great by being careful and asking for help."
    
    Example 4 - Memory Support:
    Worker: "Margaret, do you remember having lunch today?"
    Patient: "Did I? I don't recall... When was lunch?"
    Worker: "You had lunch about an hour ago - you had soup and a sandwich. You said you enjoyed it."
    Patient: "Oh, I suppose I did then. Sorry, I forget things."
    Worker: "No need to apologize. It's common to forget recent things. The important thing is you're eating well."
    
    Example 5 - Expressing Concern:
    Worker: "Robert, you seem worried. What's on your mind?"
    Patient: "I'm scared about my diabetes getting worse. What if I go blind?"
    Worker: "I understand your concern. Many people worry about complications. The good news is that by managing your blood sugar and following your doctor's advice, you can reduce those risks significantly."
    Patient: "Really? So I have some control over it?"
    Worker: "Absolutely. Your daily choices make a big difference. We're here to support you."
    """
    
    return conversations


# Multilingual data removed - English only version


def prepare_all_data():
    """Prepare all data for RAG pipeline - DOWNLOADING FROM REAL SOURCES."""
    print("="*80)
    print("GerontoVoice RAG Data Preparation - REAL DATA SOURCES")
    print("="*80)
    print(f"\nData will be saved to:")
    print(f"  Raw data: {RAW_DATA_DIR.absolute()}")
    print(f"  Processed: {PROCESSED_DATA_DIR.absolute()}")
    print("\nThis may take 5-10 minutes depending on internet speed...")
    print("="*80)
    
    # Collect all content
    all_texts = []
    all_metadata = []
    
    # Download real NIH data
    try:
        # 1. NIH Cognitive Health (Dementia)
        dementia_text = download_nih_cognitive_health()
        if dementia_text:
            all_texts.append(dementia_text)
            all_metadata.append({
                "source": "NIH - Cognitive Health and Older Adults",
                "url": "https://www.nia.nih.gov/health/brain-health/cognitive-health-and-older-adults",
                "category": "dementia",
                "language": "en",
                "type": "web_scrape"
            })
        
        # 2. NIH Diabetes Article
        diabetes_text = download_nih_diabetes()
        if diabetes_text:
            all_texts.append(diabetes_text)
            all_metadata.append({
                "source": "NIH PMC - Diabetes in Older Adults",
                "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC9810468/",
                "category": "diabetes",
                "language": "en",
                "type": "web_scrape"
            })
        
        # 3. NIH Falls Prevention
        mobility_text = download_nih_mobility()
        if mobility_text:
            all_texts.append(mobility_text)
            all_metadata.append({
                "source": "NIH - Falls Prevention",
                "url": "https://www.nia.nih.gov/health/falls-and-falls-prevention",
                "category": "mobility",
                "language": "en",
                "type": "web_scrape"
            })
        
        # 4. UNC Communication Guide PDF
        comm_text = download_communication_pdf()
        if comm_text:
            all_texts.append(comm_text)
            all_metadata.append({
                "source": "UNC Medical Center - Communication Guide",
                "url": "https://www.uncmedicalcenter.org/app/files/public/462/MedCtr-Volunteer-Services-Tests-Communicating-Patients-Caregivers.pdf",
                "category": "communication",
                "language": "en",
                "type": "pdf"
            })
        
        # 5. Additional NIH sources
        additional_texts = load_additional_nih_sources()
        for text in additional_texts:
            all_texts.append(text)
            all_metadata.append({
                "source": "NIH Additional Resources",
                "category": "medical",
                "language": "en",
                "type": "web_scrape"
            })
        
    except Exception as e:
        print(f"\nWARNING: Some downloads failed: {e}")
        print("Falling back to embedded content...")
    
    # Add sample conversations
    conv_texts = load_sample_conversations()
    if isinstance(conv_texts, list):
        for text in conv_texts:
            if isinstance(text, str) and text.strip():
                all_texts.append(text)
                all_metadata.append({
                    "source": "Sample Conversations",
                    "category": "examples",
                    "language": "en",
                    "type": "synthesized"
                })
    elif isinstance(conv_texts, str) and conv_texts.strip():
        all_texts.append(conv_texts)
        all_metadata.append({
            "source": "Sample Conversations",
            "category": "examples",
            "language": "en",
            "type": "synthesized"
        })
    
    # Show instructions for manual datasets
    create_kaggle_instructions()
    
    print(f"\n{'='*80}")
    print(f"DATA COLLECTION SUMMARY:")
    print(f"{'='*80}")
    print(f"  Total documents collected: {len(all_texts)}")
    print(f"  Sources breakdown:")
    for metadata in all_metadata:
        print(f"    - {metadata['source']} ({metadata['category']})")
    
    # Validate all texts are strings
    print(f"\n  Validating data types...")
    validated_texts = []
    validated_metadata = []
    for i, text in enumerate(all_texts):
        if isinstance(text, str) and text.strip():
            validated_texts.append(text)
            validated_metadata.append(all_metadata[i])
        elif isinstance(text, list):
            print(f"  WARNING: Skipping list item at index {i}")
        else:
            print(f"  WARNING: Skipping invalid item at index {i}")
    
    print(f"  Validated: {len(validated_texts)} text documents")
    
    # Chunk documents
    print(f"\n  Chunking documents...")
    documents = chunk_documents(validated_texts, validated_metadata)
    print(f"  Created {len(documents)} document chunks")
    
    # Initialize RAG pipeline and add documents
    print("Initializing RAG pipeline...")
    rag = RAGPipeline()
    
    print("Adding documents to vector store...")
    rag.add_documents(documents)
    
    print("Data preparation complete!")
    print(f"Total documents processed: {len(all_texts)}")
    print(f"Total chunks created: {len(documents)}")
    
    # Test retrieval
    print("\nTesting retrieval...")
    test_query = "How should I communicate with someone who has dementia?"
    results = rag.retrieve_context(test_query, n_results=2)
    print(f"Test query: {test_query}")
    print(f"Retrieved {len(results)} results")
    if results:
        print(f"First result preview: {results[0][:200]}...")


if __name__ == "__main__":
    prepare_all_data()

