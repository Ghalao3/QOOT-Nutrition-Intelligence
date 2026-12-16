# QOOT | قوت
### Nourishment, with Deeper Understanding
**QOOT — Nutrition Intelligence**

**Live Website:** https://qoot-nutrition-intelligence.onrender.com/  

---

## About QOOT

QOOT is an AI-powered nutrition application designed to help users better understand their nutritional needs and make more informed dietary choices.

By combining Artificial Intelligence with Retrieval-Augmented Generation (RAG), QOOT provides an interactive bilingual experience in Arabic and English, using a nutrition knowledge base to support relevant and context-aware responses.

## Key Features

- **AI Nutrition Assistant:** Ask nutrition-related questions and receive AI-generated responses.
- **Bilingual Support:** Interact in Arabic and English.
- **Health Profile:** Provide health and dietary information to support personalized experiences.
- **Knowledge Retrieval (RAG):** Retrieve relevant information from a nutrition knowledge base to support generated responses.
- **Clinical Nutrition:** Explore nutrition information related to health conditions within the available knowledge base.
- **Drug–Nutrient Interactions:** Explore potential interactions between medications and nutrients.
- **Image Analysis:** Upload images or use camera capture for nutrition-related tools.
- **Voice Input:** Submit questions using voice input.
- **Meal Planning:** Organize meals and dietary choices.
- **Shopping List:** Organize grocery and food requirements.
- **Food Recommendations:** Explore food alternatives and nutritional choices.

> **Disclaimer:** QOOT is an informational nutrition assistant. It is not a substitute for professional medical advice, diagnosis, or treatment.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Flask | Backend web framework |
| HTML, CSS, JavaScript | Frontend development |
| Ollama | Local AI model runtime |
| Gemma 3 4B | Default chat model |
| BGE-M3 | Default embedding model |
| ChromaDB | Vector database and retrieval |
| SQLite | Local application data storage |
| RAG | Retrieval-Augmented Generation |

## How QOOT Works

QOOT uses Retrieval-Augmented Generation (RAG) to combine AI-generated responses with information retrieved from a nutrition knowledge base.

The process:

1. The user submits a nutrition-related question.
2. The system processes the query and converts it into a vector representation using an embedding model.
3. ChromaDB searches the knowledge base for relevant information.
4. The retrieved information is combined with the user's question to provide additional context.
5. The AI model generates a response based on the available context.

The knowledge base is organized around areas such as:

- Clinical Nutrition
- Drug–Nutrient Interactions

## Project Structure

```text
QOOT/
│
├── app/
│   ├── routes/
│   ├── services/
│   ├── database/
│   ├── static/
│   ├── templates/
│   └── ...
│
├── knowledge_base/
│   ├── clinical_nutrition/
│   └── drug_nutrient/
│
├── requirements.txt
├── run.py
├── wsgi.py
├── .gitignore
└── README.md
```

*The actual project structure may vary depending on the version.*

## Requirements

- Python 3.11
- Ollama
- A compatible chat model
- A compatible embedding model
- Python dependencies listed in `requirements.txt`

## Local Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Ghalao3/QOOT-Nutrition-Intelligence.git
cd QOOT-Nutrition-Intelligence
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

On Linux or macOS:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up Ollama

Install and start Ollama, then download the models required by the application.

Default model configuration:

- **Chat Model:** `gemma3:4b`
- **Embedding Model:** `bge-m3:latest`

Ensure the model names and service configuration match the application settings.

### 5. Configure the security key

Set a strong secret value for:

```text
QOOT_SECRET_KEY
```

Never commit secret keys, credentials, or environment files to GitHub.

### 6. Run the application

```bash
python run.py
```

Once the server starts, open the local application URL displayed in the terminal.

## Environment Variables

| Variable | Description |
|---|---|
| `QOOT_SECRET_KEY` | Secret key used for session security |
| `QOOT_ENV` | Defines the application environment |
| `QOOT_COOKIE_SECURE` | Enables secure session cookies over HTTPS |
| `QOOT_OLLAMA_CHAT_URL` | Chat service endpoint |
| `QOOT_OLLAMA_EMBED_URL` | Embedding service endpoint |
| `QOOT_MODEL_NAME` | Chat model name |
| `QOOT_EMBEDDING_MODEL` | Embedding model name |

Do not commit environment files containing secrets, credentials, or API keys.

## Security and Privacy

The project includes several security measures, including:

- HttpOnly and SameSite session cookie configurations.
- Support for Secure cookies over HTTPS.
- Production startup validation for the application secret key.
- Security-related HTTP response headers.
- Parameterized SQL queries to help prevent SQL injection.

## Project Goal

QOOT aims to combine artificial intelligence and knowledge retrieval technologies to create an accessible nutrition experience, helping users better understand their nutritional needs and make more informed dietary choices.

---

**QOOT | قوت**  
*Nourishment, with Deeper Understanding.*
