# PerplexityClone Frontend

A modern, AI-powered search interface built with Next.js 16, React 19, and TypeScript. This frontend replicates the Perplexity.ai experience with intelligent search capabilities, real-time streaming responses, and a clean, intuitive user interface.

## 🔄 How It Works

The PerplexityClone frontend provides a sophisticated search interface that connects to the backend API to deliver AI-powered search results:

1. **User Authentication**: Uses Clerk for secure user authentication with sign-in/sign-up flows
2. **Search Interface**: Clean, Perplexity-style search box with mode selection (Search/Research)
3. **Query Processing**: Sends user queries to the backend API with proper context and session management
4. **Real-time Streaming**: Receives and displays streaming responses using Server-Sent Events (SSE)
5. **Result Display**: Renders structured responses with citations, images, links, and videos in organized tabs
6. **Session Management**: Maintains conversation history and context across multiple queries
7. **Library Storage**: Saves and organizes search history for easy access and reference

## 🚀 Features

- **Modern UI/UX**: Clean, minimalist interface inspired by Perplexity.ai
- **Real-time Streaming**: Live response streaming for immediate feedback
- **Multiple Search Modes**: Search and Research modes with different source configurations
- **Rich Media Support**: Display images, videos, and links alongside text answers
- **Citation System**: Proper source attribution with numbered references
- **User Authentication**: Secure authentication with Clerk integration
- **Responsive Design**: Optimized for desktop and mobile devices
- **Type Safety**: Full TypeScript implementation for robust development
- **Component Architecture**: Modular, reusable React components

## 📁 Project Structure

```
frontend/
├── app/                              # Next.js App Router
│   ├── (auth)/                       # Authentication routes
│   ├── (route)/                      # Main application routes
│   │   ├── _components/              # Route-specific components
│   │   │   └── results/              # Search result components
│   │   │       ├── AnswerView/       # Answer display component
│   │   │       │   ├── components/   # UI components
│   │   │       │   │   ├── EmptyState.tsx
│   │   │       │   │   ├── LoadingPlaceholder.tsx
│   │   │       │   │   ├── StreamingTurn.tsx
│   │   │       │   │   └── ThreadTurn.tsx
│   │   │       │   ├── hooks/        # Custom React hooks
│   │   │       │   │   ├── runSseStream.ts
│   │   │       │   │   ├── useSessionHistory.ts
│   │   │       │   │   └── useStreamingAnswer.ts
│   │   │       │   └── shared/       # Shared utilities
│   │   │       │       ├── markdownComponents.tsx
│   │   │       │       ├── types.ts
│   │   │       │       └── utils.ts
│   │   │       ├── AnswerView.tsx    # Main answer component
│   │   │       ├── ImagesView.tsx    # Image results display
│   │   │       ├── LinksView.tsx     # Link results display
│   │   │       ├── ResultTabs.tsx    # Tab navigation
│   │   │       └── VideosView.tsx    # Video results display
│   │   ├── library/                  # Library/history page
│   │   │   └── page.tsx
│   │   ├── research/                 # Research mode
│   │   │   ├── [libid]/              # Dynamic research pages
│   │   │   └── page.tsx
│   │   └── search/                   # Search mode
│   │       └── [libid]/              # Dynamic search pages
│   │           └── page.tsx
│   ├── _components/                  # Shared app components
│   │   ├── AppSidebar.tsx           # Main navigation sidebar
│   │   ├── Header.tsx               # Top header with auth
│   │   ├── search/                  # Search interface components
│   │   │   ├── ModeToggleGroup.tsx  # Search/Research mode toggle
│   │   │   ├── ModelRow.tsx         # Model selection row
│   │   │   ├── ModelSelector.tsx    # AI model selector
│   │   │   ├── SearchInputBox.tsx   # Main search input component
│   │   │   ├── SearchTextInput.tsx  # Text input field
│   │   │   ├── SourceRow.tsx        # Source selection row
│   │   │   ├── SourceSelector.tsx   # Source type selector
│   │   │   └── SubmitButton.tsx     # Search submit button
│   │   └── sidebar/                 # Sidebar components
│   │       ├── Item.tsx             # Sidebar navigation item
│   │       └── LibraryFlyout.tsx   # Library flyout menu
│   ├── favicon.ico                  # Site favicon
│   ├── globals.css                  # Global CSS styles
│   ├── layout.tsx                   # Root layout component
│   └── page.tsx                     # Homepage
├── public/                          # Static assets
├── .env.local                       # Environment variables
├── .gitignore                       # Git ignore rules
├── eslint.config.mjs                # ESLint configuration
├── next-env.d.ts                    # Next.js TypeScript types
├── next.config.ts                   # Next.js configuration
├── package.json                     # Dependencies and scripts
├── package-lock.json                # Lock file for dependencies
├── postcss.config.mjs               # PostCSS configuration
├── proxy.ts                         # Clerk middleware configuration
├── tsconfig.json                    # TypeScript configuration
└── README.md                        # This file
```

## 🛠 Technology Stack

### Core Framework
- **Next.js 16.1.1**: React framework with App Router
- **React 19.2.3**: UI library with latest features
- **TypeScript 5**: Type-safe JavaScript development

### Authentication & User Management
- **Clerk 6.36.5**: Complete authentication solution
- **User management**: Sign-in, sign-up, user profiles
- **Route protection**: Middleware-based access control

### UI & Styling
- **Tailwind CSS 4**: Utility-first CSS framework
- **Lucide React 0.548.0**: Modern icon library
- **PostCSS**: CSS processing and optimization

### Content Rendering
- **React Markdown 10.1.0**: Markdown content rendering
- **rehype-sanitize 6.0.0**: HTML sanitization for security
- **remark-gfm 4.0.1**: GitHub Flavored Markdown support

### HTTP & API
- **Axios 1.7.9**: HTTP client for API requests
- **Server-Sent Events**: Real-time streaming responses

### Development Tools
- **ESLint 9**: Code linting and quality
- **ESLint Config Next**: Next.js specific ESLint rules

## 🔧 Environment Setup

### Required Environment Variables

Create a `.env.local` file in the frontend root directory:

```env
# Backend API URL
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8000

# Clerk Authentication (get from Clerk dashboard)
NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=your_clerk_publishable_key
CLERK_SECRET_KEY=your_clerk_secret_key

# Optional: Clerk Webhook Secret
CLERK_WEBHOOK_SECRET=your_clerk_webhook_secret
```

### Clerk Setup

1. **Create Clerk Account**: Sign up at [clerk.com](https://clerk.com)
2. **Create Application**: Set up a new application in Clerk dashboard
3. **Configure Keys**: Copy publishable and secret keys to `.env.local`
4. **Set Up Redirect URLs**: Configure allowed redirect URLs in Clerk settings

### Dependencies Installation

```bash
npm install
# or
yarn install
# or
pnpm install
```

## 🌐 Application Routes

### Public Routes
- **`/`**: Homepage with search interface
- **`/sign-in`**: Sign-in page (Clerk modal)
- **`/sign-up`**: Sign-up page (Clerk modal)

### Protected Routes
- **`/search/[libid]`**: Search results page with dynamic library ID
- **`/research/[libid]`**: Research mode results page
- **`/library`**: User's search history and saved queries

### Route Structure
```
/                          # Homepage (public)
├── (auth)/                # Authentication routes
├── (route)/               # Protected application routes
│   ├── search/[libid]     # Search results
│   ├── research/[libid]   # Research results
│   └── library            # User library
└── _next/                 # Next.js internals
```

## 🎯 Core Components

### 1. SearchInputBox (`app/_components/search/SearchInputBox.tsx`)
**Main search interface component** that handles:
- Query input with auto-complete suggestions
- Mode switching between Search and Research
- Model selection (Gemini, GPT-5, etc.)
- Source configuration (Web, Academic, Social, Finance)
- Authentication flow integration
- Dynamic navigation to search results

### 2. AnswerView (`app/(route)/_components/results/AnswerView/`)
**Comprehensive answer display system** with:
- Streaming text rendering with real-time updates
- Citation system with numbered references
- Conversation thread management
- Markdown content rendering
- Loading states and empty states

### 3. AppSidebar (`app/_components/AppSidebar.tsx`)
**Main navigation sidebar** featuring:
- Home navigation with logo
- New search button
- Library flyout menu
- User authentication status
- Notification system
- Upgrade and install options

### 4. Header (`app/_components/Header.tsx`)
**Top header component** with:
- Logo and branding
- Authentication buttons (Sign in/Sign up/Log out)
- User profile integration
- Responsive design

## 🔍 Search Features

### Search Modes
- **Search Mode**: Standard web search with broad source coverage
- **Research Mode**: Deep research with academic and specialized sources

### Source Types
- **Web**: General internet search
- **Academic**: Scholarly articles and papers
- **Social**: Social media content
- **Finance**: Financial news and data

### AI Models
- **Gemini**: Google's advanced language model
- **GPT-5**: OpenAI's latest model (configurable)
- **Model Selection**: User can choose preferred AI model

### Result Views
- **Answer**: Main AI-generated response with citations
- **Links**: Web links and sources
- **Images**: Image search results
- **Videos**: Video content results

## 🔄 Real-time Streaming

### Server-Sent Events (SSE)
- **Live Updates**: Real-time text streaming as AI generates responses
- **Source Tracking**: Dynamic citation updates during streaming
- **Error Handling**: Robust error recovery and reconnection
- **Abort Control**: Proper cleanup on component unmount

### Streaming Hook (`useStreamingAnswer.ts`)
```typescript
// Key features:
- Real-time text accumulation
- Source reference management
- Conversation thread updates
- Loading state management
- Request cancellation
```

## 📚 Session Management

### Conversation History
- **Thread Management**: Maintains conversation context
- **Session Persistence**: Saves conversations across sessions
- **Follow-up Queries**: Enables contextual follow-up questions

### Library System
- **Search History**: Stores all user queries and results
- **Recent Items**: Quick access to recent searches
- **Organization**: Categorizes searches by type and date

## 🎨 UI/UX Features

### Design System
- **Typography**: Inter and Roboto Mono fonts
- **Color Scheme**: Clean neutral palette
- **Spacing**: Consistent spacing and layout
- **Responsive**: Mobile-first design approach

### Interactive Elements
- **Hover States**: Smooth transitions and feedback
- **Loading States**: Skeleton loaders and spinners
- **Error States**: User-friendly error messages
- **Empty States**: Helpful empty state designs

### Accessibility
- **Semantic HTML**: Proper HTML structure
- **ARIA Labels**: Screen reader support
- **Keyboard Navigation**: Full keyboard accessibility
- **Focus Management**: Proper focus handling

## 🚀 Running the Application

### Development Server
```bash
npm run dev
# or
yarn dev
# or
pnpm dev
```

**Server runs on**: `http://localhost:3000`

### Production Build
```bash
npm run build
npm start
```

### Code Linting
```bash
npm run lint
```

## 🔐 Authentication Flow

### Clerk Integration
1. **Sign Up**: New user registration with email/password
2. **Sign In**: Existing user authentication
3. **Session Management**: Automatic session handling
4. **Route Protection**: Middleware-based access control
5. **User Profile**: Profile management and preferences

### Protected Routes
- **Middleware**: `proxy.ts` handles route protection
- **Public Routes**: Homepage and auth pages remain public
- **Protected Routes**: Search results and library require authentication

## 📡 API Integration

### Backend Communication
- **Base URL**: Configurable via `NEXT_PUBLIC_API_BASE_URL`
- **Endpoints**: Connects to backend API endpoints
- **Streaming**: SSE for real-time responses
- **Error Handling**: Robust error management

### API Endpoints Used
- `POST /api/v1/agentic-search/stream` - Streaming search
- `GET /api/v1/library/recent` - Recent library items
- `GET /api/v1/session-history/{session_id}` - Session history

## 🎯 Key Features in Detail

### 1. Intelligent Search Interface
- **Auto-complete**: Query suggestions and completions
- **Mode Selection**: Toggle between search and research modes
- **Source Configuration**: Choose specific source types
- **Model Selection**: Select preferred AI model

### 2. Real-time Response Streaming
- **Live Text**: See responses generate in real-time
- **Citation Updates**: Sources appear as they're referenced
- **Smooth Rendering**: Optimized text rendering performance
- **Error Recovery**: Handle connection issues gracefully

### 3. Rich Content Display
- **Markdown Rendering**: Proper formatting for AI responses
- **Citation System**: Numbered references with links
- **Media Integration**: Display images and videos
- **Link Previews**: Rich link previews and metadata

### 4. User Experience
- **Responsive Design**: Works on all device sizes
- **Fast Performance**: Optimized for speed
- **Intuitive Navigation**: Easy-to-use interface
- **Accessibility**: Full accessibility support

## 🛠 Development Guidelines

### Code Organization
- **Component Structure**: Modular, reusable components
- **Type Safety**: Full TypeScript implementation
- **Custom Hooks**: Reusable logic extraction
- **Shared Utilities**: Common helper functions

### Best Practices
- **Performance**: Optimized rendering and loading
- **SEO**: Proper meta tags and structure
- **Security**: Input sanitization and XSS prevention
- **Testing**: Component testing setup

### State Management
- **Local State**: React hooks for component state
- **Server State**: API integration with proper caching
- **Session State**: Clerk for authentication state
- **URL State**: Query parameters for navigation

## 📱 Mobile Responsiveness

### Breakpoints
- **Mobile**: < 768px
- **Tablet**: 768px - 1024px
- **Desktop**: > 1024px

### Mobile Features
- **Touch Optimized**: Touch-friendly interface
- **Responsive Sidebar**: Collapsible navigation
- **Mobile Search**: Optimized search interface
- **Gesture Support**: Swipe and touch gestures

## 🔧 Configuration Files

### Next.js Configuration (`next.config.ts`)
```typescript
// Next.js 16 configuration
// App Router enabled
// TypeScript support
// Optimized for production
```

### TypeScript Configuration (`tsconfig.json`)
```json
{
  "compilerOptions": {
    "target": "ES2017",
    "lib": ["dom", "dom.iterable", "esnext"],
    "strict": true,
    "paths": {
      "@/*": ["./*"]
    }
  }
}
```

### ESLint Configuration (`eslint.config.mjs`)
```javascript
// Next.js ESLint configuration
// TypeScript support
// React best practices
```

## 🚀 Deployment

### Environment Setup
1. **Environment Variables**: Configure all required env vars
2. **Build Optimization**: Run production build
3. **Asset Optimization**: Images and fonts optimized
4. **Caching**: Proper cache headers configured

### Deployment Platforms
- **Vercel**: Recommended for Next.js applications
- **Netlify**: Alternative static hosting
- **AWS**: Custom deployment setup
- **Docker**: Containerized deployment

### Production Considerations
- **Environment Security**: Secure environment variable handling
- **Performance**: CDN and caching strategies
- **Monitoring**: Error tracking and performance monitoring
- **SEO**: Proper meta tags and structured data

## 🤝 Integration with Backend

### API Communication
- **Base URL**: Configurable backend API endpoint
- **Authentication**: User context passed to backend
- **Streaming**: Real-time SSE connection
- **Error Handling**: Comprehensive error management

### Data Flow
1. **User Query**: Frontend captures user input
2. **API Request**: Sends query to backend with context
3. **Streaming Response**: Receives real-time response
4. **UI Update**: Updates interface with streaming data
5. **Session Storage**: Saves conversation for context

## 🔐 Security Considerations

### Authentication Security
- **Clerk Integration**: Secure authentication provider
- **Session Management**: Proper session handling
- **Route Protection**: Middleware-based access control
- **CSRF Protection**: Built-in CSRF protection

### Data Security
- **Input Sanitization**: XSS prevention with rehype-sanitize
- **API Security**: Proper API key management
- **Environment Variables**: Secure environment variable handling
- **Content Security**: Proper content security policies

## 📈 Performance Optimization

### Code Splitting
- **Route-based Splitting**: Automatic code splitting by routes
- **Component Splitting**: Dynamic imports for large components
- **Lazy Loading**: Components loaded as needed

### Image Optimization
- **Next.js Image**: Optimized image loading
- **Responsive Images**: Proper image sizing
- **Format Optimization**: Modern image formats

### Caching Strategies
- **Static Assets**: Long-term caching for static files
- **API Responses**: Proper API response caching
- **Browser Caching**: Optimized browser caching

---

**Developer**: Dr. Partha Majumder

**Note**: This frontend is part of the PerplexityClone project, designed to provide a modern, AI-powered search experience similar to Perplexity.ai with real-time streaming, intelligent routing, and a clean, intuitive interface.
