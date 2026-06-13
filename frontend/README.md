# VectraMind Frontend

Modern React-based frontend for the VectraMind AI PDF chat application. Built with Next.js, TypeScript, and Tailwind CSS for a premium, responsive user experience.

## 🏗️ Architecture

```
Next.js 14 App
├── Pages
│   ├── Landing Page (/)
│   └── Dashboard (/dashboard)
├── API Client (lib/api.ts)
├── State Management (Zustand)
├── Hooks (TanStack Query)
└── UI Components
    ├── Layout (Navbar, Sidebar)
    ├── Chat (Container, Messages, Input)
    ├── Upload (Drag-drop)
    └── Common (Empty States, Spinners)
```

## 📦 Installation

### Prerequisites
- Node.js 18+
- npm or yarn
- Backend API running on `http://localhost:8000`

### Setup

```bash
cd frontend

# Install dependencies
npm install

# Create .env file
cp .env.example .env.local

# Run development server
npm run dev
```

Access the application at `http://localhost:3000`

## 🚀 Running the Application

```bash
# Development (with hot reload)
npm run dev

# Build for production
npm build

# Start production server
npm start

# Type checking
npm run type-check

# Linting
npm run lint
```

## 📁 Project Structure

```
frontend/
├── app/
│   ├── layout.tsx           # Root layout
│   ├── providers.tsx        # Query and theme providers
│   ├── page.tsx             # Landing page
│   ├── dashboard/
│   │   ├── layout.tsx       # Dashboard layout
│   │   └── page.tsx         # Dashboard home
│   └── api/                 # API routes (if needed)
├── components/
│   ├── layout/
│   │   ├── Navbar.tsx       # Top navigation
│   │   └── Sidebar.tsx      # Document sidebar
│   ├── chat/
│   │   ├── ChatContainer.tsx    # Main chat UI
│   │   ├── ChatMessage.tsx      # Message display
│   │   ├── ChatInput.tsx        # Input area
│   │   └── SourcesPanel.tsx     # Source citations
│   ├── upload/
│   │   └── DragDropZone.tsx  # File upload
│   ├── common/
│   │   ├── EmptyState.tsx    # Empty states
│   │   └── LoadingSpinner.tsx
│   └── ui/
│       └── ScrollArea.tsx    # UI utilities
├── lib/
│   ├── api.ts              # API client
│   ├── hooks.ts            # React hooks
│   └── store.ts            # Zustand state
├── styles/
│   └── globals.css         # Tailwind directives
├── public/                 # Static assets
├── .env.example           # Env template
├── tsconfig.json          # TypeScript config
├── tailwind.config.js     # Tailwind config
├── next.config.js         # Next.js config
└── package.json
```

## 🎨 Design System

### Colors

```
Primary: #0ea5e9 (Sky Blue)
Background: #ffffff (Light) / #0f172a (Dark)
Text: #0f172a (Light) / #f8fafc (Dark)
```

### Components

- **Buttons**: Primary, Secondary, Ghost variants
- **Cards**: Elevated with shadows
- **Inputs**: Styled with focus states
- **Loading**: Spinner animations
- **Typography**: Semantic HTML with Tailwind scales

## 🔗 API Integration

### API Client (`lib/api.ts`)

Axios-based client with built-in error handling and TypeScript types:

```typescript
// Upload PDF
await api.uploadDocument(file)

// List documents
const docs = await api.listDocuments()

// Send chat message
const response = await api.sendChatMessage(query, documentId)
```

### Error Handling

```typescript
import { APIError } from '@/lib/api'

try {
  await api.uploadDocument(file)
} catch (error) {
  if (error instanceof APIError) {
    console.error(`${error.status}: ${error.message}`)
  }
}
```

## 🎣 Custom Hooks

### Document Hooks

```typescript
// List all documents
const { data, isLoading, isError } = useDocuments()

// Upload document
const uploadMutation = useUploadDocument()
await uploadMutation.mutateAsync(file)

// Delete document
const deleteMutation = useDeleteDocument()
await deleteMutation.mutateAsync(documentId)
```

### Chat Hooks

```typescript
// Send chat message
const chatMutation = useChatMessage()
const response = await chatMutation.mutateAsync({
  query,
  documentId,
  sessionId
})

// List sessions
const { data: sessions } = useChatSessions()

// Get session
const { data: session } = useChatSession(sessionId)
```

## 🗂️ State Management

Using Zustand for simple, scalable state management:

```typescript
import { useAppStore } from '@/lib/store'

// In components
const selectedDocumentId = useAppStore((state) => state.selectedDocumentId)
const setSelectedDocumentId = useAppStore((state) => state.setSelectedDocumentId)

// Or with multiple selections
const { theme, sidebarOpen } = useAppStore((state) => ({
  theme: state.theme,
  sidebarOpen: state.sidebarOpen
}))
```

### Store Schema

```typescript
{
  // Theme
  theme: 'light' | 'dark'
  setTheme: (theme) => void

  // UI
  sidebarOpen: boolean
  setSidebarOpen: (open) => void

  // Selection
  selectedDocumentId: string | null
  currentSessionId: string | null

  // Loading
  isLoadingChat: boolean
  isLoadingUpload: boolean

  // Display
  showSources: boolean
}
```

## 🧪 Key Features

### Landing Page

```
- Brand hero section
- Feature highlights
- Benefits list
- CTA button to dashboard
- Responsive design
- Dark mode support
```

### Dashboard

**Sidebar:**
- Document list with upload date
- Document stats (pages, chunks)
- Delete functionality
- Document selection

**Chat Area:**
- Message display with timestamps
- Auto-scroll to latest message
- Markdown rendering
- Copy message button
- Loading states

**Sources Panel:**
- Source citations
- Page numbers
- Relevance scores
- Preview text

### Upload

- Drag-and-drop zone
- Multi-file support
- Progress feedback
- Error handling
- Success summary

### Theme

- Light/Dark mode toggle
- Next-themes integration
- Persistent theme selection
- System preference detection

## 📱 Responsive Design

Breakpoints:
- Mobile: 0px - 640px
- Tablet: 641px - 1024px
- Desktop: 1025px+

Components adapt:
- Sidebar collapses on mobile
- Sources panel hidden on mobile/tablet
- Single-column layout on small screens
- Full layout on desktop

## 🔧 Configuration

### Environment Variables

```env
# API
NEXT_PUBLIC_API_URL=http://localhost:8000

# App
NEXT_PUBLIC_APP_NAME=VectraMind
NEXT_PUBLIC_APP_DESCRIPTION=AI-Powered PDF Chat Agent

# Features
NEXT_PUBLIC_ENABLE_DARK_MODE=true
NEXT_PUBLIC_ENABLE_ANALYTICS=false
```

### Build Configuration

- `next.config.js`: Framework settings
- `tailwind.config.js`: Tailwind customization
- `tsconfig.json`: TypeScript settings
- `postcss.config.js`: CSS processing

## 🚀 Performance Optimizations

- Code splitting with dynamic imports
- Image optimization via Next.js Image
- Incremental Static Regeneration (ISR)
- Request caching with React Query
- Debounced search inputs
- Virtual scrolling for long lists
- Lazy loading of routes

### React Query Config

```typescript
staleTime: 5 minutes       // How long before data is considered stale
gcTime: 10 minutes         // How long to keep cached data
retry: 1                   // Retry failed requests once
refetchOnWindowFocus: false // Don't refetch on focus
```

## 🎯 User Flows

### Upload and Chat

1. User uploads PDF via drag-drop
2. File validated on client
3. Sent to backend
4. Document appears in sidebar
5. User clicks document to select
6. Chat interface loads
7. User types question
8. Question sent to backend
9. Answer displayed with sources
10. Sources can be viewed in panel

### Document Management

1. Hover document in sidebar
2. Delete icon appears
3. Click to delete
4. Confirmation (via toast)
5. Document removed from list

## 🐛 Debugging

### Enable Verbose Logging

```typescript
// In lib/api.ts
apiClient.interceptors.request.use(config => {
  console.log('API Request:', config)
  return config
})
```

### Browser DevTools

- React DevTools for component inspection
- Redux DevTools for Zustand state
- Network tab for API calls
- Console for errors

## 📦 Dependencies

### Core
- `next@14`: Framework
- `react@18`: UI library
- `typescript`: Type safety

### Data Management
- `@tanstack/react-query`: Server state
- `zustand`: Client state
- `axios`: HTTP client

### UI
- `tailwindcss`: Styling
- `next-themes`: Theme management
- `lucide-react`: Icons
- `react-markdown`: Markdown rendering
- `react-hot-toast`: Notifications

### Utilities
- `date-fns`: Date formatting
- `clsx`: Class names

## 🚀 Deployment

### Vercel (Recommended)

```bash
# Deploy with git push
git push origin main

# Or manually
vercel deploy
```

Environment variables:
```
NEXT_PUBLIC_API_URL=https://api.yourdomain.com
```

### Docker

```dockerfile
FROM node:18-alpine AS builder
WORKDIR /app
COPY . .
RUN npm install
RUN npm run build

FROM node:18-alpine
WORKDIR /app
COPY --from=builder /app/.next ./.next
COPY --from=builder /app/public ./public
COPY --from=builder /app/package*.json ./
RUN npm ci --only=production
EXPOSE 3000
CMD ["npm", "start"]
```

### Static Export

```bash
# Build static HTML
npm run build
# Output in `out/` directory
```

## 🔐 Security Best Practices

- API keys only in environment variables
- No sensitive data in localStorage
- HTTPS only in production
- CORS validation server-side
- Input validation client and server-side
- XSS protection via React (auto-escaping)
- CSRF protection from Next.js

## 📚 Component API

### ChatMessage

```typescript
<ChatMessage
  message={{
    role: 'user' | 'assistant',
    content: string,
    sources?: SourceCitation[],
    timestamp: string
  }}
  onSourceClick={(sources) => void}
/>
```

### ChatInput

```typescript
<ChatInput
  onSendMessage={(message: string) => void}
  isLoading?: boolean
/>
```

### DragDropZone

```typescript
<DragDropZone />
```

### SourcesPanel

```typescript
<SourcesPanel
  sources={SourceCitation[]}
/>
```

## 🤝 Contributing

- Follow existing code style
- Add TypeScript types
- Update documentation
- Test responsive layout

## 📝 License

MIT License

## 👨‍💻 Developer Notes

- Use `'use client'` for client components
- Keep components focused and single-responsibility
- Use hooks for logic reuse
- Memoize expensive computations
- Add loading and error states
- Test on mobile devices
- Check dark mode support
