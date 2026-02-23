<template>
  <div class="min-h-screen p-6">
    <div class="max-w-7xl mx-auto">
      <h1 class="text-4xl font-bold mb-8">Live Trading Monitor</h1>

      <!-- Ticker Input -->
      <div class="card mb-6">
        <h2 class="text-2xl font-semibold mb-4">Monitor Live Prices</h2>
        
        <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label class="block text-sm font-medium mb-2">Ticker Symbol</label>
            <input
              v-model="ticker"
              type="text"
              class="input w-full"
              placeholder="e.g., AAPL, TSLA"
              @keyup.enter="connectLiveData"
            />
          </div>

          <div>
            <label class="block text-sm font-medium mb-2">Strategy</label>
            <select v-model="selectedStrategy" class="select w-full">
              <option value="">Select Strategy</option>
              <option v-for="strategy in strategies" :key="strategy.name" :value="strategy.name">
                {{ strategy.name.toUpperCase().replace('_', ' ') }}
              </option>
            </select>
          </div>

          <div class="flex items-end">
            <button
              @click="connectLiveData"
              :disabled="!ticker || connecting"
              class="btn-primary w-full"
              :class="{ 'opacity-50 cursor-not-allowed': !ticker || connecting }"
            >
              {{ connecting ? 'Connecting...' : 'Start Monitoring' }}
            </button>
          </div>
        </div>
      </div>

      <!-- Live Data Display -->
      <div v-if="liveData" class="space-y-6">
        <!-- Current Price Card -->
        <div class="card">
          <div class="flex items-center justify-between mb-4">
            <h2 class="text-3xl font-bold">{{ liveData.data.company_name || liveData.data.ticker }}</h2>
            <div class="flex items-center space-x-2">
              <div class="w-3 h-3 rounded-full bg-accent-green animate-pulse"></div>
              <span class="text-text-secondary">Live</span>
            </div>
          </div>

          <div class="grid grid-cols-2 md:grid-cols-5 gap-4">
            <div>
              <p class="text-text-secondary text-sm mb-1">Current Price</p>
              <p class="text-3xl font-bold">${{ liveData.data.current_price }}</p>
            </div>

            <div>
              <p class="text-text-secondary text-sm mb-1">Open</p>
              <p class="text-2xl font-semibold">${{ liveData.data.open }}</p>
            </div>

            <div>
              <p class="text-text-secondary text-sm mb-1">High</p>
              <p class="text-2xl font-semibold text-accent-green">${{ liveData.data.high }}</p>
            </div>

            <div>
              <p class="text-text-secondary text-sm mb-1">Low</p>
              <p class="text-2xl font-semibold text-accent-red">${{ liveData.data.low }}</p>
            </div>

            <div>
              <p class="text-text-secondary text-sm mb-1">Volume</p>
              <p class="text-2xl font-semibold">{{ formatVolume(liveData.data.volume) }}</p>
            </div>
          </div>

          <p class="text-text-secondary text-sm mt-4">
            Last updated: {{ new Date(liveData.data.timestamp).toLocaleString() }}
          </p>
        </div>

        <!-- Strategy Signal -->
        <div v-if="signalData && selectedStrategy" class="card">
          <h2 class="text-2xl font-semibold mb-4">Current Strategy Signal</h2>
          
          <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div class="text-center p-4 bg-dark-bg rounded-lg">
              <p class="text-text-secondary text-sm mb-1">Signal</p>
              <p 
                class="text-3xl font-bold"
                :class="{
                  'text-accent-green': signalData.signal === 'BUY',
                  'text-accent-red': signalData.signal === 'SELL',
                  'text-text-secondary': signalData.signal === 'HOLD'
                }"
              >
                {{ signalData.signal }}
              </p>
            </div>

            <div class="text-center p-4 bg-dark-bg rounded-lg">
              <p class="text-text-secondary text-sm mb-1">Position</p>
              <p class="text-2xl font-bold">
                {{ signalData.position === 1 ? 'LONG' : signalData.position === -1 ? 'SHORT' : 'NONE' }}
              </p>
            </div>

            <div v-if="signalData.rsi" class="text-center p-4 bg-dark-bg rounded-lg">
              <p class="text-text-secondary text-sm mb-1">RSI</p>
              <p 
                class="text-2xl font-bold"
                :class="{
                  'text-accent-red': signalData.rsi > 70,
                  'text-accent-green': signalData.rsi < 30
                }"
              >
                {{ signalData.rsi }}
              </p>
            </div>

            <div class="text-center p-4 bg-dark-bg rounded-lg">
              <p class="text-text-secondary text-sm mb-1">Strategy</p>
              <p class="text-lg font-semibold">{{ selectedStrategy.toUpperCase().replace('_', ' ') }}</p>
            </div>
          </div>
        </div>

        <!-- Price History Chart -->
        <div class="card">
          <h2 class="text-2xl font-semibold mb-4">Recent Price Action</h2>
          <LivePriceChart :ticker="ticker" />
        </div>
      </div>

      <!-- Instructions -->
      <div v-else class="card text-center py-12">
        <svg class="w-16 h-16 mx-auto mb-4 text-text-secondary" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
        </svg>
        <h3 class="text-xl font-semibold mb-2">Start Monitoring Live Prices</h3>
        <p class="text-text-secondary">Enter a ticker symbol and click "Start Monitoring" to begin</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue';
import { tradingAPI, LiveDataSocket } from '../services/api';
import LivePriceChart from '../components/LivePriceChart.vue';

const ticker = ref('AAPL');
const selectedStrategy = ref('');
const strategies = ref([]);
const connecting = ref(false);
const liveData = ref(null);
const signalData = ref(null);
const ws = ref(null);
const updateInterval = ref(null);

onMounted(async () => {
  try {
    const data = await tradingAPI.getStrategies();
    strategies.value = data.strategies;
  } catch (err) {
    console.error('Failed to load strategies:', err);
  }
});

onUnmounted(() => {
  disconnectWebSocket();
  if (updateInterval.value) {
    clearInterval(updateInterval.value);
  }
});

watch(selectedStrategy, async () => {
  if (selectedStrategy.value && ticker.value) {
    await fetchSignal();
  }
});

async function connectLiveData() {
  connecting.value = true;
  
  try {
    // Fetch initial data
    const response = await tradingAPI.getLivePrice(ticker.value);
    liveData.value = response;

    // Fetch signal if strategy selected
    if (selectedStrategy.value) {
      await fetchSignal();
    }

    // Set up periodic updates (every 5 seconds)
    updateInterval.value = setInterval(async () => {
      try {
        const response = await tradingAPI.getLivePrice(ticker.value);
        liveData.value = response;

        if (selectedStrategy.value) {
          await fetchSignal();
        }
      } catch (err) {
        console.error('Error updating live data:', err);
      }
    }, 5000);

  } catch (err) {
    console.error('Failed to connect:', err);
  } finally {
    connecting.value = false;
  }
}

async function fetchSignal() {
  try {
    const response = await tradingAPI.getCurrentSignal({
      ticker: ticker.value,
      strategy: selectedStrategy.value,
      period: '1mo'
    });
    signalData.value = response;
  } catch (err) {
    console.error('Failed to fetch signal:', err);
  }
}

function disconnectWebSocket() {
  if (ws.value) {
    ws.value.disconnect();
    ws.value = null;
  }
}

function formatVolume(volume) {
  if (volume >= 1000000000) {
    return (volume / 1000000000).toFixed(2) + 'B';
  } else if (volume >= 1000000) {
    return (volume / 1000000).toFixed(2) + 'M';
  } else if (volume >= 1000) {
    return (volume / 1000).toFixed(2) + 'K';
  }
  return volume.toString();
}
</script>
