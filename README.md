# QOOT | قوت
### Nourishment, with Deeper Understanding
**QOOT — Nutrition Intelligence**

QOOT is an AI-powered nutrition application designed to help users better understand their nutritional needs and make more informed dietary choices.

By combining artificial intelligence with Retrieval-Augmented Generation (RAG), QOOT provides an interactive experience that supports both Arabic and English, using a nutrition knowledge base to help deliver relevant, context-aware information.

---

##  Key Features

- **AI Nutrition Assistant:** Interact with an AI-powered assistant to ask nutrition-related questions.
- **Bilingual Support:** Supports Arabic and English.
- **Health Profile:** Allows users to provide health and dietary information to support a more personalized experience.
- **Knowledge Retrieval (RAG):** Retrieves relevant information from the nutrition knowledge base to support generated responses.
- **Clinical Nutrition:** Provides information related to nutrition and health conditions within the scope of the available knowledge base.
- **Drug–Nutrient Interactions:** Provides information about potential interactions between medications and nutrients.
- **Image Analysis:** Supports image uploads and camera capture for nutrition-related tools.
- **Voice Input:** Allows users to submit queries using voice input.
- **Meal Planning:** Includes tools to help users organize meals and dietary choices.
- **Shopping List:** Helps users organize food and grocery requirements.
- **Food Recommendations:** Supports exploring food alternatives and nutritional choices.

> QOOT is an informational nutrition assistant. It is not a substitute for professional medical advice, diagnosis, or treatment.

---

## 🛠️ Technologies Used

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

---

##  How QOOT Works

QOOT uses **Retrieval-Augmented Generation (RAG)** to combine AI-generated responses with information retrieved from a nutrition knowledge base.

The process works as follows:

1. The user submits a nutrition-related question.
2. The system processes the query and converts it into a vector representation using an embedding model.
3. ChromaDB searches for relevant information within the knowledge base.
4. The retrieved information is combined with the user's question to provide context.
5. The AI model generates a response based on the available context.

The knowledge base includes areas such as:

- Clinical Nutrition
- Drug–Nutrient Interactions

---

##  Project Structure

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

The actual project structure may vary depending on the version.

---

##  Requirements

- Python 3.11
- Ollama
- A chat model compatible with the application configuration.
- An embedding model compatible with the application configuration.
- Required Python packages listed in `requirements.txt`.

---

##  Local Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd QOOT
```

Replace `YOUR_REPOSITORY_URL` with your GitHub repository URL.

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Activate it on Linux or macOS:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up Ollama

Install and start Ollama, then download the chat and embedding models required by the application.

Current default configuration:

- Chat Model: `gemma3:4b`
- Embedding Model: `bge-m3:latest`

Make sure the model names and service configuration match the application settings.

### 5. Configure the security key

Before sharing or deploying the application, set a strong secret value for:

```text
QOOT_SECRET_KEY
```

Never commit this secret to GitHub.

### 6. Run the application

```bash
python run.py
```

Once the server starts, open the local application URL displayed in the terminal.

---

##  Environment Variables

The application supports the following environment variables:

| Variable | Description |
|---|---|
| `QOOT_SECRET_KEY` | Secret key used for session security |
| `QOOT_ENV` | Defines the application environment |
| `QOOT_COOKIE_SECURE` | Enables secure session cookies when using HTTPS |
| `QOOT_OLLAMA_CHAT_URL` | Chat service endpoint |
| `QOOT_OLLAMA_EMBED_URL` | Embedding service endpoint |
| `QOOT_MODEL_NAME` | Chat model name |
| `QOOT_EMBEDDING_MODEL` | Embedding model name |

Do not commit environment files containing secrets, credentials, or API keys.

---

##  Security and Privacy

The project includes several security measures, such as:

- Session cookies configured with HttpOnly and SameSite attributes.
- Support for Secure cookies when using HTTPS.
- Production startup validation for the application secret key.
- Security response headers.
- Parameterized SQL queries to help prevent SQL injection.

---

##  Project Goal

QOOT aims to use artificial intelligence and knowledge retrieval technologies to provide an interactive nutrition experience that helps users better understand their dietary choices.

