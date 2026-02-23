import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const tradingAPI = {
  // Get available strategies
  async getStrategies() {
    const response = await api.get('/api/strategies');
    return response.data;
  },

  // Run backtest
  async runBacktest(params) {
    const response = await api.post('/api/backtest', params);
    return response.data;
  },

  // Get live price
  async getLivePrice(ticker) {
    const response = await api.get(`/api/live-price/${ticker}`);
    return response.data;
  },

  // Get current signal
  async getCurrentSignal(params) {
    const response = await api.post('/api/signal', params);
    return response.data;
  },

  // Health check
  async healthCheck() {
    const response = await api.get('/api/health');
    return response.data;
  },
};

// WebSocket connection for live data
export class LiveDataSocket {
  constructor(ticker) {
    this.ticker = ticker;
    this.ws = null;
    this.callbacks = {
      onMessage: null,
      onError: null,
      onClose: null,
    };
  }

  connect() {
    const WS_URL = API_BASE_URL.replace('http', 'ws');
    this.ws = new WebSocket(`${WS_URL}/ws/live/${this.ticker}`);

    this.ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (this.callbacks.onMessage) {
        this.callbacks.onMessage(data);
      }
    };

    this.ws.onerror = (error) => {
      console.error('WebSocket error:', error);
      if (this.callbacks.onError) {
        this.callbacks.onError(error);
      }
    };

    this.ws.onclose = () => {
      console.log('WebSocket closed');
      if (this.callbacks.onClose) {
        this.callbacks.onClose();
      }
    };
  }

  onMessage(callback) {
    this.callbacks.onMessage = callback;
  }

  onError(callback) {
    this.callbacks.onError = callback;
  }

  onClose(callback) {
    this.callbacks.onClose = callback;
  }

  disconnect() {
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
  }
}

export default api;
