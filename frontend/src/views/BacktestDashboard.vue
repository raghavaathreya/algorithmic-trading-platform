<template>
  <div class="min-h-screen p-6">
    <div class="max-w-7xl mx-auto">
      <h1 class="text-4xl font-bold mb-8">Backtest Dashboard</h1>

      <!-- Backtest Form -->
      <div class="card mb-6">
        <h2 class="text-2xl font-semibold mb-4">Configure Backtest</h2>
        
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <div>
            <label class="block text-sm font-medium mb-2">Ticker Symbol</label>
            <input
              v-model="form.ticker"
              type="text"
              class="input w-full"
              placeholder="e.g., AAPL, TSLA"
            />
          </div>

          <div>
            <label class="block text-sm font-medium mb-2">Strategy</label>
            <select v-model="form.strategy" class="select w-full">
              <option value="">Select Strategy</option>
              <option v-for="strategy in strategies" :key="strategy.name" :value="strategy.name">
                {{ strategy.name.toUpperCase().replace('_', ' ') }}
              </option>
            </select>
          </div>

          <div>
            <label class="block text-sm font-medium mb-2">Period</label>
            <select v-model="form.period" class="select w-full">
              <option value="1mo">1 Month</option>
              <option value="3mo">3 Months</option>
              <option value="6mo">6 Months</option>
              <option value="1y">1 Year</option>
              <option value="2y">2 Years</option>
              <option value="5y">5 Years</option>
            </select>
          </div>

          <div>
            <label class="block text-sm font-medium mb-2">Initial Capital ($)</label>
            <input
              v-model.number="form.initial_capital"
              type="number"
              class="input w-full"
              placeholder="10000"
            />
          </div>
        </div>

        <button
          @click="runBacktest"
          :disabled="loading || !form.ticker || !form.strategy"
          class="btn-primary mt-6"
          :class="{ 'opacity-50 cursor-not-allowed': loading || !form.ticker || !form.strategy }"
        >
          {{ loading ? 'Running...' : 'Run Backtest' }}
        </button>
      </div>

      <!-- Results -->
      <div v-if="results" class="space-y-6">
        <!-- Performance Metrics -->
        <div class="card">
          <h2 class="text-2xl font-semibold mb-4">Performance Metrics</h2>
          
          <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div class="text-center p-4 bg-dark-bg rounded-lg">
              <p class="text-text-secondary text-sm mb-1">Total Return</p>
              <p class="text-2xl font-bold" :class="results.total_return_pct >= 0 ? 'text-accent-green' : 'text-accent-red'">
                {{ results.total_return_pct >= 0 ? '+' : '' }}{{ results.total_return_pct.toFixed(2) }}%
              </p>
            </div>

            <div class="text-center p-4 bg-dark-bg rounded-lg">
              <p class="text-text-secondary text-sm mb-1">Final Capital</p>
              <p class="text-2xl font-bold">${{ results.final_capital.toLocaleString() }}</p>
            </div>

            <div class="text-center p-4 bg-dark-bg rounded-lg">
              <p class="text-text-secondary text-sm mb-1">Total Trades</p>
              <p class="text-2xl font-bold">{{ results.metrics.total_trades }}</p>
            </div>

            <div class="text-center p-4 bg-dark-bg rounded-lg">
              <p class="text-text-secondary text-sm mb-1">Win Rate</p>
              <p class="text-2xl font-bold">{{ results.metrics.win_rate }}%</p>
            </div>

            <div class="text-center p-4 bg-dark-bg rounded-lg">
              <p class="text-text-secondary text-sm mb-1">Sharpe Ratio</p>
              <p class="text-2xl font-bold">{{ results.metrics.sharpe_ratio }}</p>
            </div>

            <div class="text-center p-4 bg-dark-bg rounded-lg">
              <p class="text-text-secondary text-sm mb-1">Max Drawdown</p>
              <p class="text-2xl font-bold text-accent-red">{{ results.metrics.max_drawdown_pct.toFixed(2) }}%</p>
            </div>

            <div class="text-center p-4 bg-dark-bg rounded-lg">
              <p class="text-text-secondary text-sm mb-1">Profit Factor</p>
              <p class="text-2xl font-bold">{{ results.metrics.profit_factor }}</p>
            </div>

            <div class="text-center p-4 bg-dark-bg rounded-lg">
              <p class="text-text-secondary text-sm mb-1">Winning Trades</p>
              <p class="text-2xl font-bold text-accent-green">{{ results.metrics.winning_trades }}</p>
            </div>
          </div>
        </div>

        <!-- Charts -->
        <div class="card">
          <h2 class="text-2xl font-semibold mb-4">Equity Curve</h2>
          <EquityCurveChart :data="results.equity_curve" />
        </div>

        <div class="card">
          <h2 class="text-2xl font-semibold mb-4">Price Chart with Signals</h2>
          <PriceChart :data="results.chart_data" :strategy="form.strategy" />
        </div>

        <!-- Trades Table -->
        <div class="card">
          <h2 class="text-2xl font-semibold mb-4">Trade History</h2>
          <TradesTable :trades="results.trades" />
        </div>
      </div>

      <!-- Error Message -->
      <div v-if="error" class="card bg-red-900/20 border-red-500">
        <p class="text-accent-red">{{ error }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { tradingAPI } from '../services/api';
import EquityCurveChart from '../components/EquityCurveChart.vue';
import PriceChart from '../components/PriceChart.vue';
import TradesTable from '../components/TradesTable.vue';

const strategies = ref([]);
const loading = ref(false);
const error = ref(null);
const results = ref(null);

const form = ref({
  ticker: 'AAPL',
  strategy: '',
  period: '1y',
  initial_capital: 10000,
});

onMounted(async () => {
  try {
    const data = await tradingAPI.getStrategies();
    strategies.value = data.strategies;
    if (strategies.value.length > 0) {
      form.value.strategy = strategies.value[0].name;
    }
  } catch (err) {
    error.value = 'Failed to load strategies';
    console.error(err);
  }
});

async function runBacktest() {
  loading.value = true;
  error.value = null;
  results.value = null;

  try {
    const response = await tradingAPI.runBacktest(form.value);
    results.value = response;
  } catch (err) {
    error.value = err.response?.data?.detail || 'Failed to run backtest';
    console.error(err);
  } finally {
    loading.value = false;
  }
}
</script>
