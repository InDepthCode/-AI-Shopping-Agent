import React from 'react';

export default function ChatWindow({ messages, isProcessing }) {
  const formatMessage = (messageObj) => {
    // Check if this message has results at the top level
    if (messageObj.results && Array.isArray(messageObj.results)) {
      return (
        <div className="animate-fade-in">
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
            marginBottom: '1rem',
            padding: '0.75rem 1rem',
            background: 'linear-gradient(135deg, var(--success), #059669)',
            color: 'white',
            borderRadius: '0.5rem',
            fontSize: '0.875rem',
            fontWeight: '500'
          }}>
            <span style={{ fontSize: '1.2rem' }}>🎉</span>
            Found {messageObj.results.length} amazing deals!
          </div>
          <div style={{ display: 'grid', gap: '1rem' }}>
            {messageObj.results.map((product, idx) => (
              <div key={idx} className="animate-slide-in" style={{
                border: '1px solid var(--border)',
                borderRadius: '0.75rem',
                padding: '1.25rem',
                backgroundColor: 'var(--background)',
                boxShadow: 'var(--shadow)',
                transition: 'all 0.2s ease-in-out',
                cursor: 'pointer'
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.transform = 'translateY(-2px)';
                e.currentTarget.style.boxShadow = 'var(--shadow-lg)';
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.transform = 'translateY(0)';
                e.currentTarget.style.boxShadow = 'var(--shadow)';
              }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.75rem' }}>
                  <div style={{ flex: 1 }}>
                        <div style={{
                          display: 'flex',
                          justifyContent: 'space-between',
                          alignItems: 'center',
                          marginBottom: '0.25rem'
                        }}>
                          <div style={{
                            fontSize: '0.75rem',
                            fontWeight: '600',
                            color: 'var(--primary)',
                            textTransform: 'uppercase',
                            letterSpacing: '0.05em'
                          }}>
                            {product.brand}
                          </div>
                          <div style={{
                            fontSize: '0.7rem',
                            fontWeight: '500',
                            color: 'var(--text-muted)',
                            backgroundColor: 'var(--background-secondary)',
                            padding: '0.25rem 0.5rem',
                            borderRadius: '0.25rem',
                            border: '1px solid var(--border-light)'
                          }}>
                            {product.website || 'Unknown'}
                          </div>
                        </div>
                    <h4 style={{
                      margin: '0',
                      fontSize: '1rem',
                      fontWeight: '600',
                      color: 'var(--text-primary)',
                      lineHeight: '1.4'
                    }}>
                      {product.name}
                    </h4>
                  </div>
                  {product.rating !== 'Not rated' && product.rating !== 'N/A' && (
                    <div style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '0.25rem',
                      padding: '0.25rem 0.5rem',
                      backgroundColor: 'var(--warning)',
                      color: 'white',
                      borderRadius: '0.375rem',
                      fontSize: '0.75rem',
                      fontWeight: '500'
                    }}>
                      <span>⭐</span>
                      {product.rating}
                    </div>
                  )}
                </div>
                
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <div style={{
                    fontSize: '1.5rem',
                    fontWeight: '700',
                    color: 'var(--success)',
                    background: 'linear-gradient(135deg, var(--success), #059669)',
                    WebkitBackgroundClip: 'text',
                    WebkitTextFillColor: 'transparent',
                    backgroundClip: 'text'
                  }}>
                    {product.price}
                  </div>
                  {product.link !== '#' && product.link !== '' && (
                    <a
                      href={product.link}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="btn btn-primary"
                      style={{
                        fontSize: '0.75rem',
                        padding: '0.5rem 1rem',
                        textDecoration: 'none'
                      }}
                    >
                      🛒 View Deal
                    </a>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      );
    }

    // Handle regular message content
    if (typeof messageObj === 'string') {
      return messageObj;
    }

    if (typeof messageObj === 'object') {
      return JSON.stringify(messageObj, null, 2);
    }

    return String(messageObj);
  };

  // Filter out internal status messages that users don't need to see
  const shouldShowMessage = (message) => {
    const hiddenStatuses = [
      'received_command',
      'navigating', 
      'using_openai',
      'steps_from_model',
      'no_openai_key',
      'scraping',
      'filtering',
      'extracting',
      'extraction_complete',
      'fallback'
    ];
    
    // Always show user messages, completed results, and errors
    return !hiddenStatuses.includes(message.status) || 
           message.status === 'completed' || 
           message.status === 'error' ||
           message.status === 'unknown_intent';
  };

  const getStatusIcon = (status) => {
    const icons = {
      
      completed: '🎉',
      error: '❌',
      unknown_intent: '❓'
    };
    return icons[status] || '💬';
  };

  const getStatusColor = (status) => {
    const colors = {
      sent_command: 'var(--text-secondary)',
      completed: 'var(--success)',
      error: 'var(--error)',
      unknown_intent: 'var(--text-muted)'
    };
    return colors[status] || 'var(--text-secondary)';
  };

  return (
    <div style={{
      flex: 1,
      overflowY: 'auto',
      padding: '1.5rem',
      background: 'var(--background-secondary)'
    }}>
      {messages.length === 0 ? (
        <div style={{
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          height: '100%',
          color: 'var(--text-muted)',
          textAlign: 'center'
        }}>
          <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>🤖</div>
          <h3 style={{ margin: '0 0 0.5rem 0', color: 'var(--text-secondary)' }}>
            Welcome to AI Shopping Agent
          </h3>
              <p style={{ margin: '0', fontSize: '0.875rem' }}>
                Try asking: "Search laptops on Amazon and Flipkart under ₹50000"
              </p>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          {messages.filter(shouldShowMessage).map((m, i) => (
            <div key={i} className="animate-slide-in" style={{
              display: 'flex',
              alignItems: 'flex-start',
              gap: '0.75rem',
              padding: '1rem',
              backgroundColor: 'var(--background)',
              borderRadius: '0.75rem',
              boxShadow: 'var(--shadow)',
              border: '1px solid var(--border-light)'
            }}>
              <div style={{
                fontSize: '1.5rem',
                flexShrink: 0,
                marginTop: '0.125rem'
              }}>
                {getStatusIcon(m.status)}
              </div>
              <div style={{ flex: 1, minWidth: 0 }}>
                <div style={{
                  fontSize: '0.75rem',
                  fontWeight: '600',
                  color: getStatusColor(m.status),
                  textTransform: 'uppercase',
                  letterSpacing: '0.05em',
                  marginBottom: '0.25rem'
                }}>
                  {m.status.replace('_', ' ')}
                </div>
                <div style={{
                  color: 'var(--text-primary)',
                  fontSize: '0.875rem',
                  lineHeight: '1.5'
                }}>
                  {formatMessage(m)}
                </div>
              </div>
            </div>
          ))}
          
          {/* Processing indicator */}
          {isProcessing && (
            <div className="animate-slide-in" style={{
              display: 'flex',
              alignItems: 'center',
              gap: '0.75rem',
              padding: '1rem',
              backgroundColor: 'var(--background)',
              borderRadius: '0.75rem',
              boxShadow: 'var(--shadow)',
              border: '1px solid var(--border-light)',
              opacity: 0.8
            }}>
              <div style={{
                fontSize: '1.5rem',
                animation: 'spin 2s linear infinite'
              }}>
                🤖
              </div>
              <div style={{ flex: 1 }}>
                <div style={{
                  fontSize: '0.75rem',
                  fontWeight: '600',
                  color: 'var(--primary)',
                  textTransform: 'uppercase',
                  letterSpacing: '0.05em',
                  marginBottom: '0.25rem'
                }}>
                  AI Agent Working
                </div>
                <div style={{
                  color: 'var(--text-secondary)',
                  fontSize: '0.875rem',
                  lineHeight: '1.5'
                }}>
                  Searching for the best deals...
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
