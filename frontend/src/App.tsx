
import {
  useCallback,
  useEffect,
  useMemo,
  useRef,
  useState,
} from 'react'
import type { FormEvent } from 'react'
import axios from 'axios'
import {
  Bold,
  Italic,
  Underline as UnderlineIcon,
  Heading1,
  Heading2,
  List,
  ListOrdered,
  Undo2,
  Redo2,
  Plus,
  Search,
  FileText,
  Upload,
  Share2,
  Trash2,
  LogOut,
  ChevronLeft,
  Cloud,
  LoaderCircle,
  X,
  Users,
  Clock3,
  Check,
  AlertCircle,
} from 'lucide-react'
import { EditorContent, useEditor } from '@tiptap/react'
import StarterKit from '@tiptap/starter-kit'
import Underline from '@tiptap/extension-underline'
import './index.css'

const API_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'
const TOKEN_KEY = 'draftly_token'
const USER_KEY = 'draftly_user'

const api = axios.create({
  baseURL: `${API_URL}/api/v1`,
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY)

  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }

  return config
})

type User = {
  id: string
  email: string
  full_name: string
}

type Role = 'owner' | 'editor' | 'viewer'

type Share = {
  id: string
  document_id: string
  user_id: string
  email: string
  full_name: string
  role: 'editor' | 'viewer'
}

type Doc = {
  id: string
  title: string
  content: Record<string, unknown>
  owner_id: string
  created_at: string
  updated_at: string
  access_role: Role
}

type SaveStatus = 'saved' | 'saving' | 'error'

const DEMO_PASSWORD = 'DraftlyDemo123!'

function getError(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail

    if (Array.isArray(detail)) {
      return detail
        .map((item: { msg?: string }) => item.msg ?? 'Invalid input')
        .join(', ')
    }

    return detail ?? error.message
  }

  return error instanceof Error
    ? error.message
    : 'Something went wrong.'
}

function formatDate(value: string) {
  return new Date(value).toLocaleDateString(undefined, {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  })
}

function App() {
  const [user, setUser] = useState<User | null>(() => {
    try {
      const value = localStorage.getItem(USER_KEY)
      return value ? (JSON.parse(value) as User) : null
    } catch {
      return null
    }
  })

  const [documents, setDocuments] = useState<Doc[]>([])
  const [activeDocument, setActiveDocument] = useState<Doc | null>(null)
  const [view, setView] = useState<'all' | 'owned' | 'shared'>('all')
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [showShare, setShowShare] = useState(false)
  const [connection, setConnection] = useState(false)

  const uploadRef = useRef<HTMLInputElement>(null)

  const logout = useCallback(() => {
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(USER_KEY)
    setUser(null)
    setDocuments([])
    setActiveDocument(null)
  }, [])

  useEffect(() => {
    let cancelled = false

    api.get('/health')
      .then(() => {
        if (!cancelled) setConnection(true)
      })
      .catch(() => {
        if (!cancelled) setConnection(false)
      })

    return () => {
      cancelled = true
    }
  }, [])

  const loadDocuments = useCallback(async () => {
    if (!user) return

    setLoading(true)
    setError('')

    try {
      const response = await api.get<Doc[]>('/documents')
      setDocuments(response.data)
    } catch (err) {
      setError(getError(err))

      if (axios.isAxiosError(err) && err.response?.status === 401) {
        logout()
      }
    } finally {
      setLoading(false)
    }
  }, [user, logout])

  useEffect(() => {
    if (!user) return

    let cancelled = false

    const load = async () => {
      if (cancelled) return
      await loadDocuments()
    }

    void load()

    return () => {
      cancelled = true
    }
  }, [loadDocuments, user])

  async function authenticate(
    email: string,
    password: string,
    fullName?: string,
  ) {
    const response = fullName
      ? await api.post('/auth/register', {
          email,
          password,
          full_name: fullName,
        })
      : await api.post('/auth/login', {
          email,
          password,
        })

    const { access_token, user: account } = response.data

    localStorage.setItem(TOKEN_KEY, access_token)
    localStorage.setItem(USER_KEY, JSON.stringify(account))

    setUser(account)
    setError('')
  }

  async function createDocument() {
    setError('')

    try {
      const response = await api.post<Doc>('/documents', {
        title: 'Untitled document',
        content: {
          type: 'doc',
          content: [{ type: 'paragraph' }],
        },
      })

      setDocuments((current) => [response.data, ...current])
      setActiveDocument(response.data)
    } catch (err) {
      setError(getError(err))
    }
  }

  async function openDocument(document: Doc) {
    setError('')

    try {
      const response = await api.get<Doc>(
        `/documents/${document.id}`,
      )

      setActiveDocument(response.data)
    } catch (err) {
      setError(getError(err))
    }
  }

  async function importFile(file?: File) {
    if (!file) return

    setError('')

    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await api.post<Doc>(
        '/documents/import',
        formData,
      )

      setDocuments((current) => [response.data, ...current])
      setActiveDocument(response.data)
    } catch (err) {
      setError(getError(err))
    } finally {
      if (uploadRef.current) {
        uploadRef.current.value = ''
      }
    }
  }

  async function deleteDocument(document: Doc) {
    if (
      !window.confirm(
        `Delete "${document.title}"? This cannot be undone.`,
      )
    ) {
      return
    }

    try {
      await api.delete(`/documents/${document.id}`)

      setDocuments((current) =>
        current.filter((item) => item.id !== document.id),
      )

      setActiveDocument(null)
    } catch (err) {
      setError(getError(err))
    }
  }

  const updateDocumentInList = useCallback((updated: Doc) => {
    setDocuments((current) => [
      updated,
      ...current.filter((item) => item.id !== updated.id),
    ])
  }, [])

  const visibleDocuments = useMemo(() => {
    return documents.filter((document) => {
      const matchesView =
        view === 'all' ||
        (view === 'owned' && document.access_role === 'owner') ||
        (view === 'shared' && document.access_role !== 'owner')

      const matchesSearch = document.title
        .toLowerCase()
        .includes(search.toLowerCase())

      return matchesView && matchesSearch
    })
  }, [documents, view, search])

  if (!user) {
    return (
      <AuthScreen
        onAuthenticate={authenticate}
        error={error}
        setError={setError}
      />
    )
  }

  if (activeDocument) {
    return (
      <EditorScreen
        document={activeDocument}
        onBack={() => {
          setActiveDocument(null)
          void loadDocuments()
        }}
        onUpdated={updateDocumentInList}
        onDelete={() => deleteDocument(activeDocument)}
        onShare={() => setShowShare(true)}
        showShare={showShare}
        closeShare={() => setShowShare(false)}
        onLogout={logout}
      />
    )
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <FileText size={20} />
          </div>
          <span>draftly</span>
        </div>

        <button
          className="new-document"
          onClick={() => void createDocument()}
        >
          <Plus size={18} /> New document
        </button>

        <div className="sidebar-section">
          <span className="section-label">WORKSPACE</span>

          <button
            className={`nav-item ${view === 'all' ? 'active' : ''}`}
            onClick={() => setView('all')}
          >
            <FileText size={17} /> All documents
            <span className="nav-count">{documents.length}</span>
          </button>

          <button
            className={`nav-item ${view === 'owned' ? 'active' : ''}`}
            onClick={() => setView('owned')}
          >
            <FileText size={17} /> My documents
          </button>

          <button
            className={`nav-item ${view === 'shared' ? 'active' : ''}`}
            onClick={() => setView('shared')}
          >
            <Users size={17} /> Shared with me
          </button>
        </div>

        <div className="sidebar-bottom">
          <div className="user-profile">
            <div className="avatar">
              {user.full_name.charAt(0).toUpperCase()}
            </div>

            <div className="user-details">
              <strong>{user.full_name}</strong>
              <span>{user.email}</span>
            </div>

            <button
              className="icon-button"
              title="Sign out"
              onClick={logout}
            >
              <LogOut size={17} />
            </button>
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="breadcrumb">
            Workspace <span>/</span> Documents
          </div>

          <div className="topbar-right">
            <span
              className={`connection-status ${
                connection ? 'connected' : 'disconnected'
              }`}
            >
              <span className="status-dot" />
              {connection ? 'Connected' : 'API unavailable'}
            </span>
          </div>
        </header>

        <section className="workspace">
          <div className="welcome-section">
            <div>
              <p className="eyebrow">YOUR WORKSPACE</p>
              <h1>
                Good to see you, {user.full_name.split(' ')[0]}.
              </h1>
              <p className="muted">
                Create, write, and share documents with your team.
              </p>
            </div>

            <button
              className="primary-button"
              onClick={() => void createDocument()}
            >
              <Plus size={17} /> Create document
            </button>
          </div>

          {error && (
            <div className="alert error-alert">
              <AlertCircle size={17} />
              {error}
            </div>
          )}

          <div className="document-toolbar">
            <div>
              <h2>
                {view === 'all'
                  ? 'All documents'
                  : view === 'owned'
                    ? 'My documents'
                    : 'Shared with me'}
              </h2>

              <span className="muted small">
                {visibleDocuments.length} documents
              </span>
            </div>

            <div className="toolbar-actions">
              <label className="search-container">
                <Search size={17} />

                <input
                  value={search}
                  onChange={(event) => setSearch(event.target.value)}
                  placeholder="Search documents"
                />
              </label>

              <input
                ref={uploadRef}
                type="file"
                accept=".txt,.md,text/plain,text/markdown"
                hidden
                onChange={(event) =>
                  void importFile(event.target.files?.[0])
                }
              />

              <button
                className="secondary-button"
                onClick={() => uploadRef.current?.click()}
              >
                <Upload size={16} /> Import
              </button>
            </div>
          </div>

          {loading ? (
            <div className="loading-state">
              <LoaderCircle className="spin" />
              Loading documents…
            </div>
          ) : visibleDocuments.length === 0 ? (
            <div className="empty-state">
              <div className="empty-icon">
                <FileText size={28} />
              </div>

              <h3>
                {search
                  ? 'No matching documents'
                  : 'Your workspace is ready'}
              </h3>

              <p>
                {search
                  ? 'Try a different search term.'
                  : 'Create your first document or import a TXT or Markdown file.'}
              </p>

              {!search && (
                <div className="empty-actions">
                  <button
                    className="primary-button"
                    onClick={() => void createDocument()}
                  >
                    <Plus size={17} /> Create document
                  </button>

                  <button
                    className="secondary-button"
                    onClick={() => uploadRef.current?.click()}
                  >
                    <Upload size={16} /> Import a file
                  </button>
                </div>
              )}
            </div>
          ) : (
            <div className="document-grid">
              {visibleDocuments.map((document) => (
                <button
                  className="document-card"
                  key={document.id}
                  onClick={() => void openDocument(document)}
                >
                  <div className="document-card-top">
                    <div className="document-card-icon">
                      <FileText size={20} />
                    </div>

                    <span
                      className={`role-tag ${document.access_role}`}
                    >
                      {document.access_role}
                    </span>
                  </div>

                  <strong>{document.title}</strong>

                  <span className="document-date">
                    <Clock3 size={13} />
                    Edited {formatDate(document.updated_at)}
                  </span>
                </button>
              ))}
            </div>
          )}

          <footer className="workspace-footer">
            <Cloud size={15} />
            Your documents are saved to Draftly.
          </footer>
        </section>
      </main>
    </div>
  )
}

function AuthScreen({
  onAuthenticate,
  error,
  setError,
}: {
  onAuthenticate: (
    email: string,
    password: string,
    fullName?: string,
  ) => Promise<void>
  error: string
  setError: (value: string) => void
}) {
  const [mode, setMode] = useState<'login' | 'register'>('login')
  const [email, setEmail] = useState('owner@draftly.demo')
  const [password, setPassword] = useState(DEMO_PASSWORD)
  const [fullName, setFullName] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(event: FormEvent) {
    event.preventDefault()
    setBusy(true)
    setError('')

    try {
      await onAuthenticate(
        email,
        password,
        mode === 'register' ? fullName : undefined,
      )
    } catch (err) {
      setError(getError(err))
    } finally {
      setBusy(false)
    }
  }

  const demoAccounts = [
    { label: 'Owner', email: 'owner@draftly.demo' },
    { label: 'Editor', email: 'editor@draftly.demo' },
    { label: 'Viewer', email: 'viewer@draftly.demo' },
  ]

  return (
    <div className="auth-page">
      <div className="auth-card">
        <div className="brand auth-brand">
          <div className="brand-icon">
            <FileText size={20} />
          </div>
          <span>draftly</span>
        </div>

        <p className="eyebrow">YOUR TEAM'S WRITING SPACE</p>

        <h1>
          {mode === 'login' ? 'Welcome back' : 'Create your account'}
        </h1>

        <p className="muted">
          {mode === 'login'
            ? 'Sign in to continue to your workspace.'
            : 'Get started with Draftly.'}
        </p>

        <form
          onSubmit={(event) => void submit(event)}
          className="auth-form"
        >
          {mode === 'register' && (
            <label>
              Full name
              <input
                required
                minLength={2}
                value={fullName}
                onChange={(event) => setFullName(event.target.value)}
              />
            </label>
          )}

          <label>
            Email address
            <input
              type="email"
              required
              value={email}
              onChange={(event) => setEmail(event.target.value)}
            />
          </label>

          <label>
            Password
            <input
              type="password"
              required
              minLength={mode === 'register' ? 8 : 1}
              value={password}
              onChange={(event) => setPassword(event.target.value)}
            />
          </label>

          {error && (
            <div className="alert error-alert">{error}</div>
          )}

          <button
            className="primary-button full-width"
            disabled={busy}
          >
            {busy && (
              <LoaderCircle className="spin" size={17} />
            )}
            {mode === 'login' ? 'Sign in' : 'Create account'}
          </button>
        </form>

        <p className="auth-switch">
          {mode === 'login'
            ? 'New to Draftly?'
            : 'Already have an account?'}{' '}

          <button
            onClick={() => {
              setMode(mode === 'login' ? 'register' : 'login')
              setError('')
            }}
          >
            {mode === 'login'
              ? 'Create an account'
              : 'Sign in'}
          </button>
        </p>

        {mode === 'login' && (
          <div className="demo-access">
            <span className="section-label">DEMO ACCOUNTS</span>

            <p>
              All demo accounts use password:{' '}
              <strong>{DEMO_PASSWORD}</strong>
            </p>

            <div className="demo-buttons">
              {demoAccounts.map((account) => (
                <button
                  key={account.email}
                  onClick={() => {
                    setEmail(account.email)
                    setPassword(DEMO_PASSWORD)
                    setError('')
                  }}
                >
                  {account.label}
                </button>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

function EditorScreen({
  document,
  onBack,
  onUpdated,
  onDelete,
  onShare,
  showShare,
  closeShare,
  onLogout,
}: {
  document: Doc
  onBack: () => void
  onUpdated: (document: Doc) => void
  onDelete: () => void
  onShare: () => void
  showShare: boolean
  closeShare: () => void
  onLogout: () => void
}) {
  const [title, setTitle] = useState(document.title)
  const [saveStatus, setSaveStatus] = useState<SaveStatus>('saved')
  const [error, setError] = useState('')
  const [shareRefresh, setShareRefresh] = useState(0)

  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const latestContent = useRef(document.content)
  const latestTitle = useRef(document.title)
  const pendingSave = useRef<Promise<void> | null>(null)
  const mounted = useRef(true)

  const canEdit = document.access_role !== 'viewer'
  const isOwner = document.access_role === 'owner'

  const save = useCallback(
    async (
      nextTitle: string,
      nextContent: Record<string, unknown>,
    ) => {
      if (!canEdit) return

      setSaveStatus('saving')
      setError('')

      const request = api.patch<Doc>(
        `/documents/${document.id}`,
        {
          title: nextTitle.trim() || 'Untitled document',
          content: nextContent,
        },
      )

      const operation = request
        .then((response) => {
          if (!mounted.current) return

          setSaveStatus('saved')
          onUpdated(response.data)
        })
        .catch((err: unknown) => {
          if (!mounted.current) return

          setSaveStatus('error')
          setError(getError(err))
        })

      pendingSave.current = operation

      await operation
    },
    [document.id, canEdit, onUpdated],
  )

  const flushPendingSave = useCallback(async () => {
    if (timer.current) {
      clearTimeout(timer.current)
      timer.current = null

      await save(latestTitle.current, latestContent.current)
      return
    }

    if (pendingSave.current) {
      await pendingSave.current
    }
  }, [save])

  const editor = useEditor({
    extensions: [StarterKit, Underline],
    content: document.content,
    editable: canEdit,

    onUpdate: ({ editor: currentEditor }) => {
      const content = currentEditor.getJSON() as Record<string, unknown>

      latestContent.current = content
      setSaveStatus('saving')

      if (timer.current) {
        clearTimeout(timer.current)
      }

      timer.current = setTimeout(() => {
        timer.current = null
        void save(latestTitle.current, content)
      }, 800)
    },

    editorProps: {
      attributes: {
        class: 'tiptap-content',
        spellcheck: 'true',
        'aria-label': 'Document content',
      },
    },
  })

  useEffect(() => {
    mounted.current = true

    return () => {
      mounted.current = false

      if (timer.current) {
        clearTimeout(timer.current)
      }
    }
  }, [])

  useEffect(() => {
    if (!editor) return

    editor.setEditable(canEdit)
  }, [editor, canEdit])

  function changeTitle(value: string) {
    setTitle(value)
    latestTitle.current = value
  }

  async function saveTitle() {
    if (!canEdit || !title.trim()) return

    if (timer.current) {
      clearTimeout(timer.current)
      timer.current = null
    }

    await save(title, latestContent.current)
  }

  async function handleBack() {
    await flushPendingSave()
    onBack()
  }

  const toolbar = [
    {
      label: 'Bold',
      icon: <Bold size={17} />,
      action: () => editor?.chain().focus().toggleBold().run(),
      active: editor?.isActive('bold'),
    },
    {
      label: 'Italic',
      icon: <Italic size={17} />,
      action: () => editor?.chain().focus().toggleItalic().run(),
      active: editor?.isActive('italic'),
    },
    {
      label: 'Underline',
      icon: <UnderlineIcon size={17} />,
      action: () => editor?.chain().focus().toggleUnderline().run(),
      active: editor?.isActive('underline'),
    },
    {
      label: 'Heading 1',
      icon: <Heading1 size={18} />,
      action: () =>
        editor?.chain().focus().toggleHeading({ level: 1 }).run(),
      active: editor?.isActive('heading', { level: 1 }),
    },
    {
      label: 'Heading 2',
      icon: <Heading2 size={18} />,
      action: () =>
        editor?.chain().focus().toggleHeading({ level: 2 }).run(),
      active: editor?.isActive('heading', { level: 2 }),
    },
    {
      label: 'Bullet list',
      icon: <List size={18} />,
      action: () =>
        editor?.chain().focus().toggleBulletList().run(),
      active: editor?.isActive('bulletList'),
    },
    {
      label: 'Numbered list',
      icon: <ListOrdered size={18} />,
      action: () =>
        editor?.chain().focus().toggleOrderedList().run(),
      active: editor?.isActive('orderedList'),
    },
    {
      label: 'Undo',
      icon: <Undo2 size={17} />,
      action: () => editor?.chain().focus().undo().run(),
      active: false,
    },
    {
      label: 'Redo',
      icon: <Redo2 size={17} />,
      action: () => editor?.chain().focus().redo().run(),
      active: false,
    },
  ]

  return (
    <div className="editor-page">
      <header className="editor-topbar">
        <button
          className="back-button"
          onClick={() => void handleBack()}
        >
          <ChevronLeft size={19} /> Back
        </button>

        <div className="editor-brand">
          <span className="brand-icon">
            <FileText size={17} />
          </span>
          draftly
        </div>

        <div className="editor-top-actions">
          <span className="save-indicator">
            {saveStatus === 'saving' ? (
              <LoaderCircle size={14} className="spin" />
            ) : saveStatus === 'saved' ? (
              <Check size={14} />
            ) : (
              <AlertCircle size={14} />
            )}

            {saveStatus === 'saving'
              ? 'Saving…'
              : saveStatus === 'saved'
                ? 'Saved'
                : 'Save failed'}
          </span>

          {isOwner && (
            <button
              className="secondary-button"
              onClick={onShare}
            >
              <Share2 size={16} /> Share
            </button>
          )}

          {isOwner && (
            <button
              className="icon-button danger-icon"
              title="Delete document"
              onClick={onDelete}
            >
              <Trash2 size={17} />
            </button>
          )}

          <button
            className="icon-button"
            title="Sign out"
            onClick={() => {
              void flushPendingSave().finally(onLogout)
            }}
          >
            <LogOut size={17} />
          </button>
        </div>
      </header>

      <main className="editor-main">
        <div className="editor-document-meta">
          <input
            className="document-title-input"
            value={title}
            readOnly={!canEdit}
            onChange={(event) => changeTitle(event.target.value)}
            onBlur={() => void saveTitle()}
            onKeyDown={(event) => {
              if (event.key === 'Enter') {
                event.currentTarget.blur()
              }
            }}
            aria-label="Document title"
          />

          <span className={`role-tag ${document.access_role}`}>
            {document.access_role}
          </span>

          {!canEdit && (
            <span className="readonly-note">
              Read-only access
            </span>
          )}
        </div>

        {error && (
          <div className="alert error-alert">{error}</div>
        )}

        {canEdit && (
          <div className="format-toolbar">
            {toolbar.map((item) => (
              <button
                key={item.label}
                className={`toolbar-icon ${
                  item.active ? 'selected' : ''
                }`}
                title={item.label}
                aria-label={item.label}
                onClick={item.action}
                type="button"
              >
                {item.icon}
              </button>
            ))}
          </div>
        )}

        <div className="paper">
          <EditorContent editor={editor} />
        </div>

        <p className="editor-footer">
          {canEdit
            ? 'Changes are saved automatically.'
            : 'You have read-only access to this document.'}
        </p>
      </main>

      {showShare && (
        <ShareDialog
          documentId={document.id}
          onClose={closeShare}
          refreshKey={shareRefresh}
          onChanged={() =>
            setShareRefresh((value) => value + 1)
          }
        />
      )}
    </div>
  )
}

function ShareDialog({
  documentId,
  onClose,
  refreshKey,
  onChanged,
}: {
  documentId: string
  onClose: () => void
  refreshKey: number
  onChanged: () => void
}) {
  const [shares, setShares] = useState<Share[]>([])
  const [email, setEmail] = useState('')
  const [role, setRole] = useState<'editor' | 'viewer'>('viewer')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  const loadShares = useCallback(async () => {
    try {
      const response = await api.get<Share[]>(
        `/documents/${documentId}/shares`,
      )

      setShares(response.data)
    } catch (err) {
      setError(getError(err))
    }
  }, [documentId])

  useEffect(() => {
    let cancelled = false

    const load = async () => {
      if (!cancelled) {
        await loadShares()
      }
    }

    void load()

    return () => {
      cancelled = true
    }
  }, [loadShares, refreshKey])

  async function addShare(event: FormEvent) {
    event.preventDefault()
    setBusy(true)
    setError('')

    try {
      await api.post(`/documents/${documentId}/shares`, {
        email,
        role,
      })

      setEmail('')
      await loadShares()
      onChanged()
    } catch (err) {
      setError(getError(err))
    } finally {
      setBusy(false)
    }
  }

  async function removeShare(shareId: string) {
    try {
      await api.delete(
        `/documents/${documentId}/shares/${shareId}`,
      )

      await loadShares()
      onChanged()
    } catch (err) {
      setError(getError(err))
    }
  }

  return (
    <div
      className="modal-backdrop"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget) {
          onClose()
        }
      }}
    >
      <section className="share-dialog">
        <div className="modal-heading">
          <div>
            <h2>Share document</h2>
            <p className="muted small">
              Invite someone to collaborate.
            </p>
          </div>

          <button
            className="icon-button"
            onClick={onClose}
            aria-label="Close sharing dialog"
          >
            <X size={19} />
          </button>
        </div>

        <form
          className="share-form"
          onSubmit={(event) => void addShare(event)}
        >
          <label>
            Email address
            <input
              type="email"
              required
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              placeholder="name@example.com"
            />
          </label>

          <label>
            Permission
            <select
              value={role}
              onChange={(event) =>
                setRole(event.target.value as 'editor' | 'viewer')
              }
            >
              <option value="viewer">Viewer — can read</option>
              <option value="editor">Editor — can make changes</option>
            </select>
          </label>

          <button
            className="primary-button full-width"
            disabled={busy}
          >
            {busy ? 'Sharing…' : 'Share document'}
          </button>
        </form>

        {error && (
          <div className="alert error-alert">{error}</div>
        )}

        <div className="share-list">
          <h3>People with access</h3>

          {shares.length === 0 ? (
            <p className="muted small">
              No one else has access yet.
            </p>
          ) : (
            shares.map((share) => (
              <div className="share-person" key={share.id}>
                <div className="avatar small-avatar">
                  {share.full_name.charAt(0).toUpperCase()}
                </div>

                <div className="share-person-info">
                  <strong>{share.full_name}</strong>
                  <span>{share.email}</span>
                </div>

                <span className={`role-tag ${share.role}`}>
                  {share.role}
                </span>

                <button
                  className="icon-button danger-icon"
                  title={`Remove ${share.full_name}`}
                  onClick={() => void removeShare(share.id)}
                >
                  <Trash2 size={16} />
                </button>
              </div>
            ))
          )}
        </div>
      </section>
    </div>
  )
}

export default App
