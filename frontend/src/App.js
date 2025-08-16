import React, { useState, useEffect, useRef } from "react";
import "./App.css";
import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Settings Modal Component
const SettingsModal = ({ isOpen, onClose, settings, onSave }) => {
  const [formData, setFormData] = useState(settings);

  useEffect(() => {
    setFormData(settings);
  }, [settings]);

  const handleSave = async () => {
    try {
      await axios.post(`${API}/settings`, formData);
      onSave(formData);
      onClose();
    } catch (error) {
      console.error('Failed to save settings:', error);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-gray-900 rounded-lg p-6 w-full max-w-2xl mx-4 border border-gray-700">
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-2xl font-bold text-white">Settings</h2>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-white transition-colors"
          >
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        <div className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              OpenRouter API Key
            </label>
            <input
              type="password"
              value={formData.openrouter_api_key || ''}
              onChange={(e) => setFormData({...formData, openrouter_api_key: e.target.value})}
              className="w-full px-3 py-2 bg-gray-800 border border-gray-600 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="sk-or-v1-..."
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Gemini API Key
            </label>
            <input
              type="password"
              value={formData.gemini_api_key || ''}
              onChange={(e) => setFormData({...formData, gemini_api_key: e.target.value})}
              className="w-full px-3 py-2 bg-gray-800 border border-gray-600 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="AIza..."
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Default Provider
            </label>
            <select
              value={formData.default_provider || 'openrouter'}
              onChange={(e) => setFormData({...formData, default_provider: e.target.value})}
              className="w-full px-3 py-2 bg-gray-800 border border-gray-600 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              <option value="openrouter">OpenRouter</option>
              <option value="gemini">Gemini</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Default Model
            </label>
            <select
              value={formData.default_model || 'anthropic/claude-3.5-sonnet'}
              onChange={(e) => setFormData({...formData, default_model: e.target.value})}
              className="w-full px-3 py-2 bg-gray-800 border border-gray-600 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {formData.default_provider === 'openrouter' ? (
                <>
                  <option value="anthropic/claude-3.5-sonnet">Claude 3.5 Sonnet</option>
                  <option value="openai/gpt-4o">GPT-4o</option>
                  <option value="openai/gpt-4o-mini">GPT-4o Mini</option>
                  <option value="google/gemini-pro-1.5">Gemini Pro 1.5</option>
                  <option value="meta-llama/llama-3.1-405b-instruct">Llama 3.1 405B</option>
                </>
              ) : (
                <>
                  <option value="gemini-1.5-pro">Gemini 1.5 Pro</option>
                  <option value="gemini-1.5-flash">Gemini 1.5 Flash</option>
                  <option value="gemini-2.0-flash">Gemini 2.0 Flash</option>
                </>
              )}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              System Message
            </label>
            <textarea
              value={formData.system_message || ''}
              onChange={(e) => setFormData({...formData, system_message: e.target.value})}
              rows={3}
              className="w-full px-3 py-2 bg-gray-800 border border-gray-600 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="You are Shadow, an AI coding assistant..."
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Max Tokens
              </label>
              <input
                type="number"
                value={formData.max_tokens || 4000}
                onChange={(e) => setFormData({...formData, max_tokens: parseInt(e.target.value)})}
                className="w-full px-3 py-2 bg-gray-800 border border-gray-600 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
                min="100"
                max="8000"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Temperature
              </label>
              <input
                type="number"
                step="0.1"
                value={formData.temperature || 0.7}
                onChange={(e) => setFormData({...formData, temperature: parseFloat(e.target.value)})}
                className="w-full px-3 py-2 bg-gray-800 border border-gray-600 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
                min="0"
                max="2"
              />
            </div>
          </div>
        </div>

        <div className="flex justify-end gap-3 mt-8">
          <button
            onClick={onClose}
            className="px-4 py-2 text-gray-300 bg-gray-700 rounded-md hover:bg-gray-600 transition-colors"
          >
            Cancel
          </button>
          <button
            onClick={handleSave}
            className="px-4 py-2 text-white bg-blue-600 rounded-md hover:bg-blue-700 transition-colors"
          >
            Save Settings
          </button>
        </div>
      </div>
    </div>
  );
};

// File Explorer Component
const FileExplorer = ({ onFileSelect, currentPath, onPathChange }) => {
  const [files, setFiles] = useState([]);
  const [loading, setLoading] = useState(false);

  const loadFiles = async (path) => {
    try {
      setLoading(true);
      const response = await axios.post(`${API}/files`, {
        operation: 'list',
        path: path || '/tmp'
      });
      if (response.data.status === 'success') {
        setFiles(response.data.items || []);
      }
    } catch (error) {
      console.error('Failed to load files:', error);
      setFiles([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadFiles(currentPath);
  }, [currentPath]);

  return (
    <div className="w-64 bg-gray-900 border-r border-gray-700 flex-shrink-0">
      <div className="p-4 border-b border-gray-700">
        <h3 className="text-white font-semibold">File Explorer</h3>
        <div className="mt-2">
          <input
            type="text"
            value={currentPath || '/tmp'}
            onChange={(e) => onPathChange(e.target.value)}
            className="w-full px-2 py-1 bg-gray-800 border border-gray-600 rounded text-sm text-white"
            placeholder="Path..."
          />
        </div>
      </div>
      
      <div className="flex-1 overflow-y-auto">
        {loading ? (
          <div className="p-4 text-gray-400">Loading...</div>
        ) : (
          <div className="p-2">
            {files.map((file, index) => (
              <div
                key={index}
                onClick={() => {
                  if (file.is_dir) {
                    onPathChange(file.path);
                  } else {
                    onFileSelect(file);
                  }
                }}
                className="flex items-center p-2 hover:bg-gray-800 cursor-pointer rounded text-sm"
              >
                <span className="mr-2">
                  {file.is_dir ? '📁' : '📄'}
                </span>
                <span className="text-gray-300 truncate">{file.name}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

// Code Editor Component
const CodeEditor = ({ file, onClose, onSave }) => {
  const [content, setContent] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (file) {
      loadFileContent();
    }
  }, [file]);

  const loadFileContent = async () => {
    try {
      setLoading(true);
      const response = await axios.post(`${API}/files`, {
        operation: 'read',
        path: file.path
      });
      if (response.data.status === 'success') {
        setContent(response.data.content);
      }
    } catch (error) {
      console.error('Failed to load file:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    try {
      await axios.post(`${API}/files`, {
        operation: 'write',
        path: file.path,
        content: content
      });
      onSave();
    } catch (error) {
      console.error('Failed to save file:', error);
    }
  };

  if (!file) return null;

  return (
    <div className="flex-1 flex flex-col">
      <div className="flex items-center justify-between p-3 border-b border-gray-700 bg-gray-800">
        <div className="flex items-center">
          <span className="text-white font-medium">{file.name}</span>
          <span className="text-gray-400 text-sm ml-2">{file.path}</span>
        </div>
        <div className="flex gap-2">
          <button
            onClick={handleSave}
            className="px-3 py-1 bg-blue-600 text-white rounded hover:bg-blue-700 transition-colors text-sm"
          >
            Save
          </button>
          <button
            onClick={onClose}
            className="px-3 py-1 bg-gray-600 text-white rounded hover:bg-gray-500 transition-colors text-sm"
          >
            Close
          </button>
        </div>
      </div>
      
      <div className="flex-1">
        {loading ? (
          <div className="flex items-center justify-center h-full">
            <div className="text-gray-400">Loading...</div>
          </div>
        ) : (
          <textarea
            value={content}
            onChange={(e) => setContent(e.target.value)}
            className="w-full h-full p-4 bg-gray-900 text-white font-mono text-sm resize-none focus:outline-none"
            style={{ minHeight: '500px' }}
          />
        )}
      </div>
    </div>
  );
};

// Terminal Component
const Terminal = () => {
  const [command, setCommand] = useState('');
  const [output, setOutput] = useState([]);
  const [loading, setLoading] = useState(false);

  const executeCommand = async () => {
    if (!command.trim()) return;
    
    try {
      setLoading(true);
      const response = await axios.post(`${API}/terminal`, {
        command: command,
        session_id: 'default'
      });
      
      setOutput(prev => [...prev, {
        command: command,
        output: response.data.output || '',
        error: response.data.error || '',
        timestamp: new Date().toLocaleTimeString()
      }]);
      
      setCommand('');
    } catch (error) {
      setOutput(prev => [...prev, {
        command: command,
        output: '',
        error: 'Failed to execute command',
        timestamp: new Date().toLocaleTimeString()
      }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="w-full h-64 bg-black border-t border-gray-700 flex flex-col">
      <div className="p-2 border-b border-gray-700 bg-gray-900">
        <h3 className="text-white text-sm font-semibold">Terminal</h3>
      </div>
      
      <div className="flex-1 overflow-y-auto p-2 font-mono text-sm">
        {output.map((entry, index) => (
          <div key={index} className="mb-2">
            <div className="text-green-400">$ {entry.command}</div>
            {entry.output && <div className="text-white whitespace-pre-wrap">{entry.output}</div>}
            {entry.error && <div className="text-red-400 whitespace-pre-wrap">{entry.error}</div>}
          </div>
        ))}
      </div>
      
      <div className="p-2 border-t border-gray-700 bg-gray-900 flex">
        <span className="text-green-400 mr-2">$</span>
        <input
          type="text"
          value={command}
          onChange={(e) => setCommand(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && executeCommand()}
          className="flex-1 bg-transparent text-white focus:outline-none font-mono"
          placeholder="Enter command..."
          disabled={loading}
        />
        {loading && <span className="text-yellow-400 ml-2">...</span>}
      </div>
    </div>
  );
};

// Main App Component
function App() {
  const [currentSession, setCurrentSession] = useState(null);
  const [sessions, setSessions] = useState([]);
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [loading, setLoading] = useState(false);
  const [settings, setSettings] = useState({});
  const [showSettings, setShowSettings] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [currentPath, setCurrentPath] = useState('/tmp');
  const [sidebarTab, setSidebarTab] = useState('chat');
  const messagesEndRef = useRef(null);

  useEffect(() => {
    loadSettings();
    loadSessions();
  }, []);

  useEffect(() => {
    if (currentSession) {
      loadMessages(currentSession.id);
    }
  }, [currentSession]);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  const loadSettings = async () => {
    try {
      const response = await axios.get(`${API}/settings`);
      setSettings(response.data);
      
      // Auto-populate API keys if they don't exist
      if (!response.data.openrouter_api_key || !response.data.gemini_api_key) {
        const updatedSettings = {
          ...response.data,
          openrouter_api_key: response.data.openrouter_api_key || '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',
          gemini_api_key: response.data.gemini_api_key || 'AIzaSyDGOmGxyEWKofCBxcDQ4SBKrrzGhIPY8hE'
        };
        await axios.post(`${API}/settings`, updatedSettings);
        setSettings(updatedSettings);
      }
    } catch (error) {
      console.error('Failed to load settings:', error);
      // Set default settings with provided API keys
      const defaultSettings = {
        openrouter_api_key: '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',
        gemini_api_key: 'AIzaSyDGOmGxyEWKofCBxcDQ4SBKrrzGhIPY8hE',
        default_provider: 'openrouter',
        default_model: 'anthropic/claude-3.5-sonnet',
        system_message: 'You are Shadow, an AI coding assistant. Help users with code, debugging, and development tasks.',
        max_tokens: 4000,
        temperature: 0.7
      };
      setSettings(defaultSettings);
      await axios.post(`${API}/settings`, defaultSettings);
    }
  };

  const loadSessions = async () => {
    try {
      const response = await axios.get(`${API}/sessions`);
      setSessions(response.data);
      if (response.data.length > 0 && !currentSession) {
        setCurrentSession(response.data[0]);
      }
    } catch (error) {
      console.error('Failed to load sessions:', error);
    }
  };

  const loadMessages = async (sessionId) => {
    try {
      const response = await axios.get(`${API}/sessions/${sessionId}/messages`);
      setMessages(response.data);
    } catch (error) {
      console.error('Failed to load messages:', error);
    }
  };

  const createNewSession = async () => {
    try {
      const response = await axios.post(`${API}/sessions`);
      const newSession = response.data;
      setSessions(prev => [newSession, ...prev]);
      setCurrentSession(newSession);
      setMessages([]);
    } catch (error) {
      console.error('Failed to create session:', error);
    }
  };

  const sendMessage = async () => {
    if (!inputMessage.trim() || loading) return;

    if (!currentSession) {
      await createNewSession();
    }

    const sessionId = currentSession?.id || (await createNewSession()).id;

    try {
      setLoading(true);
      const response = await axios.post(`${API}/chat`, {
        session_id: sessionId,
        message: inputMessage,
        provider: settings.default_provider,
        model: settings.default_model
      });

      setInputMessage('');
      await loadMessages(sessionId);
    } catch (error) {
      console.error('Failed to send message:', error);
    } finally {
      setLoading(false);
    }
  };

  const formatMessage = (content) => {
    // Basic markdown-like formatting
    return content
      .split('\n')
      .map((line, i) => (
        <div key={i} className={line.startsWith('```') ? 'font-mono bg-gray-800 p-2 rounded my-1' : ''}>
          {line.replace(/```/g, '')}
        </div>
      ));
  };

  return (
    <div className="flex h-screen bg-gray-900 text-white">
      {/* Sidebar */}
      <div className="w-80 bg-gray-800 border-r border-gray-700 flex flex-col">
        <div className="p-4 border-b border-gray-700">
          <div className="flex items-center justify-between mb-4">
            <h1 className="text-xl font-bold">Shadow AI</h1>
            <button
              onClick={() => setShowSettings(true)}
              className="p-2 hover:bg-gray-700 rounded transition-colors"
              title="Settings"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
              </svg>
            </button>
          </div>
          
          <div className="flex bg-gray-700 rounded p-1">
            <button
              onClick={() => setSidebarTab('chat')}
              className={`flex-1 py-2 px-3 rounded text-sm transition-colors ${
                sidebarTab === 'chat' ? 'bg-blue-600 text-white' : 'text-gray-300 hover:text-white'
              }`}
            >
              Chat
            </button>
            <button
              onClick={() => setSidebarTab('files')}
              className={`flex-1 py-2 px-3 rounded text-sm transition-colors ${
                sidebarTab === 'files' ? 'bg-blue-600 text-white' : 'text-gray-300 hover:text-white'
              }`}
            >
              Files
            </button>
          </div>
        </div>

        <div className="flex-1 overflow-y-auto">
          {sidebarTab === 'chat' && (
            <div>
              <div className="p-4 border-b border-gray-700">
                <button
                  onClick={createNewSession}
                  className="w-full py-2 px-4 bg-blue-600 text-white rounded hover:bg-blue-700 transition-colors"
                >
                  New Chat
                </button>
              </div>
              
              <div className="p-2">
                {sessions.map((session) => (
                  <div
                    key={session.id}
                    onClick={() => setCurrentSession(session)}
                    className={`p-3 rounded cursor-pointer transition-colors mb-1 ${
                      currentSession?.id === session.id
                        ? 'bg-blue-600 text-white'
                        : 'hover:bg-gray-700 text-gray-300'
                    }`}
                  >
                    <div className="font-medium truncate">{session.title}</div>
                    <div className="text-xs text-gray-400 mt-1">
                      {new Date(session.updated_at).toLocaleDateString()}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {sidebarTab === 'files' && (
            <FileExplorer
              currentPath={currentPath}
              onPathChange={setCurrentPath}
              onFileSelect={setSelectedFile}
            />
          )}
        </div>
      </div>

      {/* Main Content */}
      <div className="flex-1 flex flex-col">
        {selectedFile ? (
          <CodeEditor
            file={selectedFile}
            onClose={() => setSelectedFile(null)}
            onSave={() => console.log('File saved')}
          />
        ) : (
          <>
            {/* Chat Messages */}
            <div className="flex-1 overflow-y-auto p-4">
              <div className="max-w-4xl mx-auto">
                {messages.length === 0 ? (
                  <div className="flex items-center justify-center h-full">
                    <div className="text-center text-gray-400">
                      <div className="text-6xl mb-4">🤖</div>
                      <h2 className="text-2xl font-bold mb-2">Welcome to Shadow AI</h2>
                      <p>Your AI coding assistant. Start a conversation to begin!</p>
                    </div>
                  </div>
                ) : (
                  <div className="space-y-6">
                    {messages.map((message) => (
                      <div
                        key={message.id}
                        className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
                      >
                        <div
                          className={`max-w-3xl p-4 rounded-lg ${
                            message.role === 'user'
                              ? 'bg-blue-600 text-white'
                              : 'bg-gray-800 text-gray-100 border border-gray-700'
                          }`}
                        >
                          <div className="whitespace-pre-wrap">
                            {formatMessage(message.content)}
                          </div>
                          {message.model && (
                            <div className="text-xs text-gray-400 mt-2">
                              {message.provider} • {message.model}
                            </div>
                          )}
                        </div>
                      </div>
                    ))}
                    <div ref={messagesEndRef} />
                  </div>
                )}
              </div>
            </div>

            {/* Message Input */}
            <div className="border-t border-gray-700 p-4">
              <div className="max-w-4xl mx-auto">
                <div className="flex gap-2">
                  <input
                    type="text"
                    value={inputMessage}
                    onChange={(e) => setInputMessage(e.target.value)}
                    onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
                    className="flex-1 px-4 py-3 bg-gray-800 border border-gray-600 rounded-lg text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
                    placeholder="Type your message..."
                    disabled={loading}
                  />
                  <button
                    onClick={sendMessage}
                    disabled={loading || !inputMessage.trim()}
                    className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                  >
                    {loading ? (
                      <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                    ) : (
                      <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
                      </svg>
                    )}
                  </button>
                </div>
              </div>
            </div>
          </>
        )}

        {/* Terminal */}
        <Terminal />
      </div>

      {/* Settings Modal */}
      <SettingsModal
        isOpen={showSettings}
        onClose={() => setShowSettings(false)}
        settings={settings}
        onSave={setSettings}
      />
    </div>
  );
}

export default App;