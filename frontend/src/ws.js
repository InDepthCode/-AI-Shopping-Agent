const WS_URL = `${window.location.protocol === 'https:' ? 'wss' : 'ws'}://${window.location.host}/ws`;

export function createSocket(onMessage) {
  console.log('Connecting to WebSocket:', WS_URL);
  const ws = new WebSocket(WS_URL);
  
  ws.onopen = () => {
    console.log('✅ WebSocket connected successfully');
  };
  
  ws.onmessage = (ev) => {
    console.log('📨 Received WebSocket message:', ev.data);
    try {
      const data = JSON.parse(ev.data);
      onMessage(data);
    } catch (error) {
      console.error('❌ Error parsing WebSocket message:', error);
    }
  };
  
  ws.onerror = (error) => {
    console.error('❌ WebSocket error:', error);
  };
  
  ws.onclose = (event) => {
    console.log('🔌 WebSocket closed:', event.code, event.reason);
  };
  
  return ws;
}
