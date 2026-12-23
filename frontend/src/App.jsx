
import { useState, useRef } from 'react'
import ReactMarkdown from 'react-markdown'
import {
  Bot, Upload, FileText, MessageSquare, Send,
  Plus, Trash2, Menu, X, Sparkles, Loader2,
  CheckCircle2, AlertCircle, BookOpen, Paperclip
} from 'lucide-react'
import './App.css'

function App() {
  const [documents, setDocuments] = useState([])
  const [messages, setMessages] = useState([])
  const [question, setQuestion] = useState('')
  const [uploading, setUploading] = useState(false)
  const [asking, setAsking] = useState(false)
  const [error, setError] = useState('')
  const [mobileSidebar, setMobileSidebar] = useState(false)
  const fileInput = useRef(null)

  const uploadPDF = async (file) => {
    if (!file) return

    if (!file.name.toLowerCase().endsWith('.pdf')) {
      setError('Please select a PDF file.')
      return
    }

    if (file.size > 10 * 1024 * 1024) {
      setError('PDF size cannot exceed 10 MB.')
      return
    }

    setError('')
    setUploading(true)

    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await fetch('/api/upload', {
        method: 'POST',
        body: formData,
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'PDF upload failed.')
      }

      setDocuments((previous) => [
        ...previous,
        {
          id: Date.now(),
          name: file.name,
          result: data,
        },
      ])

      setMessages((previous) => [
        ...previous,
        {
          role: 'assistant',
          content: `Successfully processed "${file.name}". You can now ask questions about your document.`,
        },
      ])
    } catch (err) {
      setError(err.message || 'Could not connect to the backend.')
    } finally {
      setUploading(false)
      if (fileInput.current) fileInput.current.value = ''
    }
  }

  const askQuestion = async (event) => {
    event.preventDefault()

    const userQuestion = question.trim()

    if (!userQuestion || asking) return

    setError('')
    setQuestion('')
    setMessages((previous) => [
      ...previous,
      { role: 'user', content: userQuestion },
    ])

    setAsking(true)

    try {
      const response = await fetch('/api/ask', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ question: userQuestion }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Unable to generate an answer.')
      }

      setMessages((previous) => [
        ...previous,
        {
          role: 'assistant',
          content: data.answer,
          sources: data.sources || [],
        },
      ])
    } catch (err) {
      setError(err.message || 'Could not connect to the backend.')
    } finally {
      setAsking(false)
    }
  }

  const newChat = () => {
    setMessages([])
    setError('')
  }

  const getSourceName = (source) => {
    if (typeof source === 'string') return source

    return (
      source.document_name ||
      source.filename ||
      source.source ||
      source.file_name ||
      `Source ${source.chunk_id || ''}`
    )
  }

  return (
    <div className="app-container">

      {/* Mobile sidebar backdrop */}
      {mobileSidebar && (
        <div
          className="sidebar-backdrop"
          onClick={() => setMobileSidebar(false)}
        />
      )}

      {/* SIDEBAR */}
      <aside className={`sidebar ${mobileSidebar ? 'sidebar-open' : ''}`}>

        <div className="brand">
          <div className="brand-icon">
            <Bot size={25} />
          </div>

          <div>
            <h2>RAG<span>AI</span></h2>
            <p>DOCUMENT INTELLIGENCE</p>
          </div>

          <button
            className="mobile-close"
            onClick={() => setMobileSidebar(false)}
          >
            <X size={20} />
          </button>
        </div>

        <button className="new-chat-btn" onClick={newChat}>
          <Plus size={18} />
          New conversation
        </button>

        <div className="sidebar-section">
          <div className="section-heading">
            <span>YOUR WORKSPACE</span>
          </div>

          <div className="nav-item active">
            <MessageSquare size={18} />
            <span>AI Assistant</span>
          </div>

          <div className="documents-heading">
            <div>
              <FileText size={17} />
              <span>Documents</span>
            </div>
            <span className="document-count">{documents.length}</span>
          </div>

          <div className="document-list">
            {documents.length === 0 ? (
              <p className="empty-documents">
                No documents uploaded yet.
              </p>
            ) : (
              documents.map((doc) => (
                <div className="document-item" key={doc.id}>
                  <FileText size={16} />
                  <span title={doc.name}>{doc.name}</span>
                  <CheckCircle2 size={15} className="success-icon" />
                </div>
              ))
            )}
          </div>
        </div>

        <div className="sidebar-bottom">
          <div className="backend-status">
            <span className="status-dot" />
            <div>
              <strong>RAG Backend</strong>
              <p>Connection checked on request</p>
            </div>
          </div>

          <p className="sidebar-footer">POWERED BY GEMINI AI</p>
        </div>

      </aside>

      {/* MAIN CONTENT */}
      <main className="main-content">

        <header className="topbar">
          <div className="topbar-left">
            <button
              className="mobile-menu"
              onClick={() => setMobileSidebar(true)}
            >
              <Menu size={22} />
            </button>

            <div>
              <h3>AI Assistant</h3>
              <p>Ask questions about your documents</p>
            </div>
          </div>

          <div className="topbar-right">
            <span className="model-badge">
              <Sparkles size={14} />
              Gemini AI
            </span>
          </div>
        </header>

        {/* CHAT AREA */}
        <section className="chat-area">

          {messages.length === 0 ? (

            <div className="welcome-screen">
              <div className="welcome-icon">
                <Sparkles size={30} />
              </div>

              <span className="welcome-label">
                YOUR DOCUMENT INTELLIGENCE ASSISTANT
              </span>

              <h1>
                Understand your documents.
                <br />
                <span>Get intelligent answers.</span>
              </h1>

              <p className="welcome-description">
                Upload your PDF documents and let AI find relevant
                information, answer your questions and provide sources.
              </p>

              <div className="welcome-cards">

                <div className="welcome-card">
                  <div className="feature-icon purple">
                    <Upload size={21} />
                  </div>
                  <h3>Upload documents</h3>
                  <p>Upload PDF files up to 10 MB.</p>
                </div>

                <div className="welcome-card">
                  <div className="feature-icon blue">
                    <MessageSquare size={21} />
                  </div>
                  <h3>Ask anything</h3>
                  <p>Ask questions in natural language.</p>
                </div>

                <div className="welcome-card">
                  <div className="feature-icon green">
                    <BookOpen size={21} />
                  </div>
                  <h3>Get cited answers</h3>
                  <p>Explore the sources behind answers.</p>
                </div>

              </div>

              <div className="upload-prompt">
                <button
                  className="primary-upload-btn"
                  onClick={() => fileInput.current?.click()}
                  disabled={uploading}
                >
                  {uploading ? (
                    <Loader2 size={18} className="spin" />
                  ) : (
                    <Upload size={18} />
                  )}

                  {uploading ? 'Processing PDF...' : 'Upload your first PDF'}
                </button>

                <p>PDF format · Maximum file size 10 MB</p>
              </div>
            </div>

          ) : (

            <div className="messages-container">

              {messages.map((message, index) => (

                <div
                  className={`message-row ${message.role}`}
                  key={index}
                >

                  <div className="message-avatar">
                    {message.role === 'assistant' ? (
                      <Bot size={20} />
                    ) : (
                      <span>You</span>
                    )}
                  </div>

                  <div className="message-body">

                    <div className="message-author">
                      {message.role === 'assistant' ? 'RAG AI' : 'You'}
                    </div>

                    <div className="message-text">
                      {message.role === 'assistant' ? (
                        <ReactMarkdown>{message.content}</ReactMarkdown>
                      ) : (
                        message.content
                      )}
                    </div>

                    {/* CLICKABLE PDF SOURCES */}
                    {message.sources?.length > 0 && (
                      <div className="sources-box">

                        <div className="sources-title">
                          <BookOpen size={16} />
                          Sources ({message.sources.length})
                        </div>

                        {message.sources.map((source, sourceIndex) => (
                          <div
                            className="source-item"
                            key={sourceIndex}
                          >

                            <FileText size={15} />

                            {typeof source === 'object' &&
                            source.document_id != null ? (

                              <a
                                href={`/api/documents/${source.document_id}/file`}
                                target="_blank"
                                rel="noopener noreferrer"
                              >
                                {getSourceName(source)}
                              </a>

                            ) : (

                              <span>{getSourceName(source)}</span>

                            )}

                            {typeof source === 'object' &&
                            source.chunk_index != null && (
                              <small>
                                Chunk {source.chunk_index + 1}
                              </small>
                            )}

                          </div>
                        ))}

                      </div>
                    )}

                  </div>

                </div>

              ))}

              {asking && (
                <div className="message-row assistant">

                  <div className="message-avatar">
                    <Bot size={20} />
                  </div>

                  <div className="message-body">
                    <div className="message-author">RAG AI</div>

                    <div className="thinking">
                      <Loader2 size={17} className="spin" />
                      Searching documents and generating answer...
                    </div>
                  </div>

                </div>
              )}

            </div>

          )}

        </section>

        {/* ERROR MESSAGE */}
        {error && (
          <div className="error-message">
            <AlertCircle size={17} />
            <span>{error}</span>

            <button onClick={() => setError('')}>
              <X size={16} />
            </button>
          </div>
        )}

        {/* CHAT INPUT */}
        <footer className="chat-footer">

          <form className="chat-input-container" onSubmit={askQuestion}>

            <input
              type="file"
              accept=".pdf,application/pdf"
              ref={fileInput}
              hidden
              onChange={(event) => uploadPDF(event.target.files?.[0])}
            />

            <button
              type="button"
              className="attach-btn"
              title="Upload PDF"
              onClick={() => fileInput.current?.click()}
              disabled={uploading}
            >
              <Paperclip size={20} />
            </button>

            <input
              type="text"
              placeholder="Ask a question about your documents..."
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              disabled={asking}
            />

            <button
              type="submit"
              className="send-btn"
              disabled={!question.trim() || asking}
              title="Send question"
            >
              {asking ? (
                <Loader2 size={19} className="spin" />
              ) : (
                <Send size={19} />
              )}
            </button>

          </form>

          <p className="footer-note">
            AI-generated answers can contain mistakes. Verify important
            information with the original documents.
          </p>

        </footer>

      </main>

    </div>
  )
}

export default App
