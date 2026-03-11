# PerplexityClone

A sophisticated AI-powered search application that replicates the Perplexity.ai experience with intelligent query routing, real-time streaming responses, and a modern web interface.

## 🚀 Features

- **Intelligent Search Routing**: Automatically decides between web search, direct AI answers, or clarification requests
- **Real-time Streaming**: Live response streaming using Server-Sent Events for immediate feedback
- **Multi-source Integration**: Powered by Tavily API for comprehensive web search with citations
- **AI Summarization**: Google Gemini 2.5 Flash for intelligent content summarization
- **Modern UI/UX**: Clean, responsive interface built with Next.js 16 and React 19
- **User Authentication**: Secure authentication with Clerk integration
- **Session Management**: Persistent conversation history and context
- **Rich Media Support**: Display images, videos, and links alongside text answers

## 🏗️ Architecture

### Backend (Python/FastAPI)
- **FastAPI**: High-performance async web framework
- **Intelligent Routing**: Smart query analysis and path selection
- **Tavily Integration**: Web search with caching and error handling
- **Gemini AI**: Advanced LLM for content summarization
- **Streaming Support**: Real-time response streaming
- **Session Storage**: Conversation history and context management

### Frontend (Next.js/React)
- **Next.js 16**: Modern React framework with App Router
- **React 19**: Latest React features and optimizations
- **TypeScript**: Type-safe development
- **Tailwind CSS**: Modern utility-first styling
- **Clerk Authentication**: Complete user management system
- **Responsive Design**: Mobile-first approach

## 🛠 Tech Stack

**Backend**: Python, FastAPI, Tavily API, Google Gemini, LangChain
**Frontend**: Next.js, React 19, TypeScript, Tailwind CSS, Clerk
**Database**: Session-based storage with conversation history
**Authentication**: Clerk with secure user management

## 📱 Key Features

- **Search Modes**: Standard search and deep research modes
- **Source Types**: Web, Academic, Social, and Finance sources
- **Citation System**: Proper source attribution with numbered references
- **Real-time Updates**: Live streaming responses with progressive loading
- **Library System**: Organized search history and saved queries
- **Cross-platform**: Works seamlessly on desktop and mobile devices

## 🚀 Quick Start

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/PerplexityClone.git
cd PerplexityClone
```

2. **Backend Setup**
```bash
cd backend
pip install -r requirements.txt
# Configure .env with TAVILY_API_KEY and GEMINI_API_KEY
python main.py
```

3. **Frontend Setup**
```bash
cd frontend
npm install
# Configure .env.local with Clerk keys and API URL
npm run dev
```

4. **Access the Application**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000

## 🔧 Configuration

### Backend Environment Variables
```env
TAVILY_API_KEY=your_tavily_api_key
GEMINI_API_KEY=your_gemini_api_key
TAVILY_CACHE_TTL_SECONDS=600
```

### Frontend Environment Variables
```env
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000
NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=your_clerk_key
CLERK_SECRET_KEY=your_clerk_secret
```

## 📁 Project Structure

```
PerplexityClone/
├── backend/                 # Python FastAPI backend
│   ├── src/app/            # Application source code
│   ├── main.py             # Main application entry
│   └── requirements.txt    # Python dependencies
├── frontend/               # Next.js React frontend
│   ├── app/                # Next.js App Router
│   ├── components/         # React components
│   └── package.json        # Node.js dependencies
├── z_Concepts/             # Development notebooks
└── README.md              # This file
```

## 🌟 Highlights

- **Production Ready**: Comprehensive error handling, logging, and monitoring
- **Scalable Architecture**: Modular design with clean separation of concerns
- **Developer Friendly**: Full TypeScript support, comprehensive documentation
- **Modern Stack**: Latest versions of Next.js, React, and Python frameworks
- **Security First**: Proper authentication, input sanitization, and API security

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

## 👨‍💻 Developer

**Dr. Partha Majumder**

---

Built with ❤️ using modern web technologies to create an intelligent, AI-powered search experience.
