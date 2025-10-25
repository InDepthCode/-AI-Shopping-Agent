import React, { useState } from 'react';

export default function ChatInput({ onSend }) {
  const [text, setText] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSend = async () => {
    if (text.trim() === '' || isLoading) return;
    
    setIsLoading(true);
    onSend(text);
    setText('');
    
    // Reset loading state after a short delay
    setTimeout(() => setIsLoading(false), 1000);
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div style={{
      padding: '1.5rem',
      borderTop: '1px solid var(--border)',
      backgroundColor: 'var(--background)',
      display: 'flex',
      gap: '0.75rem',
      alignItems: 'flex-end'
    }}>
      <div style={{ flex: 1, position: 'relative' }}>
        <input
          type="text"
          value={text}
          onChange={e => setText(e.target.value)}
          onKeyPress={handleKeyPress}
              placeholder="Ask me to find products... (e.g., 'Search laptops on Amazon and Flipkart under ₹50000')"
          className="input"
          disabled={isLoading}
          style={{
            paddingRight: text.trim() ? '3rem' : '1rem',
            fontSize: '0.875rem',
            resize: 'none'
          }}
        />
        {text.trim() && (
          <div style={{
            position: 'absolute',
            right: '0.75rem',
            top: '50%',
            transform: 'translateY(-50%)',
            fontSize: '0.75rem',
            color: 'var(--text-muted)',
            fontWeight: '500'
          }}>
            Press Enter to send
          </div>
        )}
      </div>
      <button
        onClick={handleSend}
        disabled={text.trim() === '' || isLoading}
        className="btn btn-primary"
        style={{
          padding: '0.75rem 1.5rem',
          fontSize: '0.875rem',
          opacity: text.trim() === '' || isLoading ? 0.5 : 1,
          cursor: text.trim() === '' || isLoading ? 'not-allowed' : 'pointer',
          minWidth: '4rem'
        }}
      >
        {isLoading ? (
          <>
            <div style={{
              width: '1rem',
              height: '1rem',
              border: '2px solid transparent',
              borderTop: '2px solid currentColor',
              borderRadius: '50%',
              animation: 'spin 1s linear infinite'
            }} />
            <span style={{ marginLeft: '0.5rem' }}>Sending...</span>
          </>
        ) : (
          <>
            <span>🚀</span>
            Send
          </>
        )}
      </button>
      
      <style jsx>{`
        @keyframes spin {
          0% { transform: rotate(0deg); }
          100% { transform: rotate(360deg); }
        }
      `}</style>
    </div>
  );
}
