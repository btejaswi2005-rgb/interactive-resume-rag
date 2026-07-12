import os
import chromadb
from google import genai
from pypdf import PdfReader

# 1. Start the GenAI Client (Make sure your GEMINI_API_KEY environment variable is set)
client = genai.Client()

# 2. Setup your local database "filing cabinet" inside your laptop memory
chroma_client = chromadb.Client()
collection = chroma_client.create_collection(name="my_resume_db")

# 3. Read the PDF resume instead of a text file
# 🚨 CHANGE "your_resume.pdf" to your actual file name!
pdf_filename = "resume.pdf" 

print(f"⏳ Reading and parsing '{pdf_filename}'...")
reader = PdfReader(pdf_filename)
pdf_content = ""

# Loop through every page in the PDF and extract the text
for page in reader.pages:
    text = page.extract_text()
    if text:
        pdf_content += text + "\n"

# 4. Put the extracted PDF text into your filing cabinet
collection.add(
    documents=[pdf_content],
    ids=["resume_doc"]
)
print("✅ Step 1 Done: Your PDF Resume is securely indexed in your local database!")
print("-" * 60)
print("🚀 The AI Agent is ready! Chat with your resume below.")
print("👉 Type your question and press Enter. Type 'exit' to quit the program.")
print("-" * 60)

# 5. Start a continuous loop for live chatting
while True:
    # Accept live input from the terminal
    user_question = input("\n👤 You: ")
    
    # Check if you want to quit the chat
    if user_question.lower() == 'exit':
        print("\n🤖 Agent: Goodbye! Best of luck crushing those 4th-year placements!")
        break
        
    # Skip empty inputs if you accidentally just press enter
    if not user_question.strip():
        continue

    # 6. RETRIEVAL: Search the database for the answer based on your live question
    db_search = collection.query(
        query_texts=[user_question],
        n_results=1
    )
    retrieved_fact = db_search['documents'][0][0]

    # 7. GENERATION: Combine your live question with the resume data and ask Gemini
    final_prompt = (
        f"You are a helpful career advisor agent. Answer the question using only the provided resume context.\n"
        f"If the answer cannot be found in the resume, politely state that the information isn't present.\n\n"
        f"Context: {retrieved_fact}\n"
        f"Question: {user_question}"
    )

    response = client.models.generate_content(
        model='gemini-3.5-flash',
        contents=final_prompt,
    )

    print(f"🤖 Agent: {response.text}")