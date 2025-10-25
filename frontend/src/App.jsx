import React, { useState, useEffect } from 'react';
import ChatWindow from './ChatWindow';
import ChatInput from './ChatInput';
import { createSocket } from './ws';

function App() {
  const [messages, setMessages] = useState([]);
  const [ws, setWs] = useState(null);
  const [isConnected, setIsConnected] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);

  useEffect(() => {
    let socket;
    let reconnectTimeout;
    
    const connect = () => {
      socket = createSocket((data) => {
        console.log('📨 App received message:', data);
        setMessages(msgs => [...msgs, data]);
        
        // Show processing indicator for internal statuses
        const processingStatuses = ['received_command', 'navigating', 'using_openai', 'scraping', 'filtering', 'extracting'];
        if (processingStatuses.includes(data.status)) {
          setIsProcessing(true);
        } else if (data.status === 'completed' || data.status === 'error') {
          setIsProcessing(false);
        }
      });
      
      socket.onopen = () => {
        setIsConnected(true);
        console.log('✅ App: WebSocket connected');
        // Clear any pending reconnection
        if (reconnectTimeout) {
          clearTimeout(reconnectTimeout);
          reconnectTimeout = null;
        }
      };
      
      socket.onclose = () => {
        setIsConnected(false);
        console.log('🔌 App: WebSocket disconnected');
        // Attempt to reconnect after 3 seconds
        reconnectTimeout = setTimeout(() => {
          console.log('🔄 Attempting to reconnect...');
          connect();
        }, 3000);
      };
      
      socket.onerror = (error) => {
        console.error('❌ App: WebSocket error:', error);
        setIsConnected(false);
      };
      
      setWs(socket);
    };
    
    connect();
    
    return () => {
      if (reconnectTimeout) {
        clearTimeout(reconnectTimeout);
      }
      if (socket) {
        socket.close();
      }
    }
  }, []);

  const sendCommand = (text) => {
    if (ws && ws.readyState === WebSocket.OPEN) {
      console.log('📤 Sending command:', text);
      ws.send(JSON.stringify({ text }));
      setMessages(msgs => [...msgs, { status: 'sent_command', message: text }]);
      setIsProcessing(true);
    } else {
      console.error('❌ Cannot send command - WebSocket not connected');
      setMessages(msgs => [...msgs, { status: 'error', message: 'WebSocket not connected' }]);
    }
  };

  return (
    <div className="animate-fade-in" style={{
      width: '100%',
      maxWidth: '800px',
      margin: '0 auto'
    }}>
      {/* Header */}
      <div className="card" style={{
        padding: '2rem',
        marginBottom: '1.5rem',
        textAlign: 'center'
      }}>
        <h1 style={{
          margin: '0 0 0.5rem 0',
          fontSize: '2.5rem',
          fontWeight: '700',
          background: 'linear-gradient(135deg, var(--primary), var(--primary-dark))',
          WebkitBackgroundClip: 'text',
          WebkitTextFillColor: 'transparent',
          backgroundClip: 'text'
        }}>
          🤖 AI Shopping Agent
        </h1>
            <p style={{
              margin: '0',
              color: 'var(--text-secondary)',
              fontSize: '1.1rem'
            }}>
              Find the best deals across multiple websites with AI-powered search
            </p>
      </div>

      {/* Status Indicator */}
      <div className={`card animate-slide-in ${isConnected ? 'status-connected' : 'status-disconnected'}`} style={{
        padding: '1rem',
        marginBottom: '1.5rem',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        gap: '0.5rem',
        fontSize: '0.875rem',
        fontWeight: '500'
      }}>
        <span style={{ fontSize: '1.2rem' }}>
          {isConnected ? '🟢' : '🔴'}
        </span>
        {isConnected ? 'Connected to AI Agent' : 'Disconnected - Retrying...'}
      </div>

      {/* Chat Interface */}
      <div className="card" style={{
        padding: '0',
        overflow: 'hidden',
        height: '600px',
        display: 'flex',
        flexDirection: 'column'
      }}>
        <ChatWindow messages={messages} isProcessing={isProcessing} />
        <ChatInput onSend={sendCommand} />
      </div>
    </div>
  );
}

export default App;
