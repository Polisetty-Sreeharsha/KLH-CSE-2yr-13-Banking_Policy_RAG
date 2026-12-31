
import {
  LayoutDashboard,
  MessageSquareText,
  Building2,
  FileText,
  GitCompareArrows,
  ChartNoAxesCombined,
  Settings,
  Search,
  Bell,
  ChevronDown,
  ArrowUpRight,
  ShieldCheck,
  Database,
  Sparkles,
  Clock3,
  Plus,
} from 'lucide-react'

import './App.css'

import { useState } from 'react'
import { askPolicyQuestion, type AskResponse } from './services/api'
import ReactMarkdown from 'react-markdown'
import { BrowserRouter, Routes, Route } from 'react-router-dom'

const navigation = [
  { label: 'Overview', icon: LayoutDashboard },
  { label: 'AI Assistant', icon: MessageSquareText },
  { label: 'Banks & Institutions', icon: Building2 },
  { label: 'Policy Documents', icon: FileText },
  { label: 'Policy Comparison', icon: GitCompareArrows },
  { label: 'Analytics', icon: ChartNoAxesCombined },
]

function App() {
  const [question, setQuestion] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<AskResponse | null>(null)
  const [error, setError] = useState('')
  const [selectedPdfPage, setSelectedPdfPage] = useState<number | null>(null)

  const handleAsk = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault()

    if (!question.trim()) {
      setError('Please enter a question.')
      return
    }

    try {
      setLoading(true)
      setError('')
      setResult(null)

      const data = await askPolicyQuestion(question.trim())
      setResult(data)
    } catch (err) {
      console.error(err)
      setError('Unable to get an answer. Please check whether the backend is running.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app-container">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <ShieldCheck size={24} />
          </div>
          <div>
            <h2>Policy<span>AI</span></h2>
            <p>BANKING INTELLIGENCE</p>
          </div>
        </div>

        <div className="workspace-label">WORKSPACE</div>

        <nav className="navigation">
          {navigation.map((item, index) => {
            const Icon = item.icon

            return (
              <button
                key={item.label}
                className={`nav-item ${index === 0 ? 'active' : ''}`}
                type="button"
              >
                <Icon size={19} />
                <span>{item.label}</span>
                {item.label === 'AI Assistant' && (
                  <span className="new-label">AI</span>
                )}
              </button>
            )
          })}
        </nav>

        <div className="sidebar-bottom">
          <button className="nav-item" type="button">
            <Settings size={19} />
            <span>Settings</span>
          </button>

          <div className="sidebar-user">
            <div className="avatar">SP</div>
            <div className="user-details">
              <strong>Administrator</strong>
              <span>Project Workspace</span>
            </div>
            <ChevronDown size={16} />
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="breadcrumb">
            <span>Workspace</span>
            <span>/</span>
            <strong>Overview</strong>
          </div>

          <div className="topbar-actions">
            <div className="search-box">
              <Search size={17} />
              <input placeholder="Search anything..." />
              <kbd>⌘ K</kbd>
            </div>

            <button className="icon-button" type="button" aria-label="Notifications">
              <Bell size={19} />
              <span className="notification-dot" />
            </button>

            <div className="topbar-profile">
              <div className="avatar">SP</div>
              <ChevronDown size={15} />
            </div>
          </div>
        </header>

        <div className="dashboard">
          <section className="welcome-section">
            <div>
              <div className="eyebrow">
                <Sparkles size={15} />
                INTELLIGENT POLICY MANAGEMENT
              </div>
              <h1>Good evening, Administrator</h1>
              <p>
                Your banking policy intelligence workspace. Explore,
                understand and compare policies with AI.
              </p>
            </div>

            <button className="primary-button" type="button">
              <Plus size={18} />
              Ask AI Assistant
            </button>
          </section>

          <section className="stats-grid">
            <div className="stat-card">
              <div className="stat-heading">
                <span>Total Institutions</span>
                <div className="stat-icon blue">
                  <Building2 size={19} />
                </div>
              </div>
              <h2>01</h2>
              <p>Institutions currently indexed</p>
            </div>

            <div className="stat-card">
              <div className="stat-heading">
                <span>Policy Documents</span>
                <div className="stat-icon purple">
                  <FileText size={19} />
                </div>
              </div>
              <h2>01</h2>
              <p>Official document ingested</p>
            </div>

            <div className="stat-card">
              <div className="stat-heading">
                <span>Indexed Chunks</span>
                <div className="stat-icon green">
                  <Database size={19} />
                </div>
              </div>
              <h2>338</h2>
              <p>Searchable policy passages</p>
            </div>

            <div className="stat-card">
              <div className="stat-heading">
                <span>AI Engine</span>
                <div className="stat-icon orange">
                  <Sparkles size={19} />
                </div>
              </div>
              <h2 className="engine-status">Gemini</h2>
              <p>Answer generation engine</p>
            </div>
          </section>

          <section className="content-grid">
            <div className="panel assistant-panel">
              <div className="panel-heading">
                <div>
                  <h3>AI Policy Assistant</h3>
                  <p>Get answers from official banking policies.</p>
                </div>
                <div className="online-indicator">
                  <span />
                  AI READY
                </div>
              </div>

              <div className="assistant-hero">
                <div className="assistant-symbol">
                  <Sparkles size={27} />
                </div>
                <h2>What would you like to know?</h2>
                <p>
                  Ask questions about KYC, customer due diligence,
                  banking regulations and more.
                </p>

                <form className="question-input" onSubmit={handleAsk}>
                  <input
                    value={question}
                    onChange={(event) => setQuestion(event.target.value)}
                    placeholder="Ask a question about banking policies..."
                    aria-label="Ask a banking policy question"
                    disabled={loading}
                  />

                  <button
                    type="submit"
                    aria-label="Submit question"
                    disabled={loading}
                  >
                    {loading ? '...' : <ArrowUpRight size={19} />}
                  </button>
                </form>

                <div className="suggestions">
                  <span>Try asking:</span>

                  <button
                    type="button"
                    onClick={() => setQuestion('What are the KYC requirements?')}
                  >
                    KYC requirements
                  </button>

                  <button
                    type="button"
                    onClick={() => setQuestion('What are the customer due diligence requirements?')}
                  >
                    Customer due diligence
                  </button>
                </div>

                {error && (
                  <div className="response-error">
                    {error}
                  </div>
                )}

                {loading && (
                  <div className="response-loading">
                    <span className="loading-spinner" />
                    <span>Analysing banking policies and generating your answer...</span>
                  </div>
                )}

                {result && (
                  <div className="answer-result">
                    <div className="answer-heading">
                      <h3>AI Generated Answer</h3>
                      <span className={result.answer_reliability.is_reliable ? 'verified-badge' : 'review-badge'}>
                        {result.answer_reliability.status}
                      </span>
                    </div>

                    <p className="answer-question">{result.question}</p>

                    <div className="answer-content">
                      <ReactMarkdown>
                        {result.answer}
                      </ReactMarkdown>
                    </div>

                    <div className="citation-section">
                      <h4>Policy Sources</h4>

                      {result.sources.map((source, index) => (
                        <button
                          className="citation-item"
                          type="button"
                          key={`${source.document}-${source.page}-${index}`}
                          onClick={() => setSelectedPdfPage(source.page)}
                        >
                          <FileText size={17} />
                          <div>
                            <strong>{source.document}</strong>
                            <span>{source.issuer} · Page {source.page}</span>
                          </div>
                        </button>
                      ))}
                    </div>

                    <div className="citation-validation">
                      <ShieldCheck size={17} />
                      Citation validation: {result.citation_validation.valid_citations}/
                      {result.citation_validation.total_citations} valid
                    </div>
                  </div>
                )}
              </div>
            </div>

            {selectedPdfPage !== null && (
              <div className="panel pdf-viewer-panel">
                <div className="panel-heading">
                  <div>
                    <h3>Policy Document Viewer</h3>
                    <p>RBI Commercial Banks – KYC Directions, 2025</p>
                  </div>

                  <button
                    className="text-button"
                    type="button"
                    onClick={() => setSelectedPdfPage(null)}
                  >
                    Close
                  </button>
                </div>

                <div className="pdf-page-label">
                  Viewing page {selectedPdfPage}
                </div>

                <iframe
                  key={selectedPdfPage}
                  title="RBI KYC Policy PDF"
                  src={`http://127.0.0.1:8000/policy-pdfs/rbi_commercial_banks_kyc_2025.pdf#page=${selectedPdfPage}`}
                  className="policy-pdf-frame"
                />
              </div>
            )}

            <div className="panel system-panel">
              <div className="panel-heading">
                <div>
                  <h3>System Overview</h3>
                  <p>Platform components</p>
                </div>
                <ShieldCheck size={21} className="system-shield" />
              </div>

              <div className="system-row">
                <div className="system-item-icon">
                  <Database size={18} />
                </div>
                <div className="system-item-text">
                  <strong>PostgreSQL</strong>
                  <span>Metadata database</span>
                </div>
                <span className="status-pill">Configured</span>
              </div>

              <div className="system-row">
                <div className="system-item-icon">
                  <Search size={18} />
                </div>
                <div className="system-item-text">
                  <strong>ChromaDB</strong>
                  <span>Vector search engine</span>
                </div>
                <span className="status-pill">Configured</span>
              </div>

              <div className="system-row">
                <div className="system-item-icon">
                  <Sparkles size={18} />
                </div>
                <div className="system-item-text">
                  <strong>Gemini AI</strong>
                  <span>Language model</span>
                </div>
                <span className="status-pill">Configured</span>
              </div>

              <div className="system-note">
                <ShieldCheck size={16} />
                Backend integration and live health checks are next.
              </div>
            </div>
          </section>

          <section className="panel activity-panel">
            <div className="panel-heading">
              <div>
                <h3>Recent Activity</h3>
                <p>Your latest workspace activity</p>
              </div>
              <button className="text-button" type="button">
                View all <ArrowUpRight size={15} />
              </button>
            </div>

            <div className="activity-row">
              <div className="activity-icon">
                <MessageSquareText size={18} />
              </div>
              <div className="activity-details">
                <strong>Customer due diligence requirements</strong>
                <span>RBI Commercial Banks – KYC Directions, 2025</span>
              </div>
              <span className="activity-type">AI Query</span>
              <span className="activity-time">
                <Clock3 size={14} /> Recent test
              </span>
            </div>

            <div className="activity-row">
              <div className="activity-icon document">
                <FileText size={18} />
              </div>
              <div className="activity-details">
                <strong>RBI KYC Directions indexed</strong>
                <span>103-page policy document · 338 searchable chunks</span>
              </div>
              <span className="activity-type">Document</span>
              <span className="activity-time">
                <Clock3 size={14} /> Recent
              </span>
            </div>
          </section>

          <footer className="dashboard-footer">
            <span>PolicyAI · Banking Policy Intelligence Platform</span>
            <span>Frontend preview · Live backend integration pending</span>
          </footer>
        </div>
      </main>
    </div>
  )
}

export default App
