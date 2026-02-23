<template>
  <div class="w-full">
    <canvas ref="chartCanvas"></canvas>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import { tradingAPI } from '../services/api';
import {
  Chart,
  LineController,
  LineElement,
  PointElement,
  LinearScale,
  CategoryScale,
  Title,
  Tooltip,
  Legend
} from 'chart.js';

Chart.register(
  LineController,
  LineElement,
  PointElement,
  LinearScale,
  CategoryScale,
  Title,
  Tooltip,
  Legend
);

const props = defineProps({
  ticker: {
    type: String,
    required: true
  }
});

const chartCanvas = ref(null);
let chart = null;
let updateInterval = null;

onMounted(async () => {
  await fetchHistoricalData();
  startLiveUpdates();
});

onUnmounted(() => {
  if (updateInterval) {
    clearInterval(updateInterval);
  }
  if (chart) {
    chart.destroy();
  }
});

async function fetchHistoricalData() {
  try {
    // Fetch last 30 days of data for context
    const response = await tradingAPI.runBacktest({
      ticker: props.ticker,
      strategy: 'rsi',
      period: '1mo',
      initial_capital: 10000
    });

    if (response.chart_data && response.chart_data.length > 0) {
      createChart(response.chart_data);
    }
  } catch (err) {
    console.error('Failed to fetch historical data:', err);
  }
}

function createChart(data) {
  if (!chartCanvas.value) return;

  const ctx = chartCanvas.value.getContext('2d');
  
  const labels = data.map(d => 
    new Date(d.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
  );

  const prices = data.map(d => d.close);

  chart = new Chart(ctx, {
    type: 'line',
    data: {
      labels: labels,
      datasets: [
        {
          label: 'Price',
          data: prices,
          borderColor: '#2196f3',
          backgroundColor: 'rgba(33, 150, 243, 0.1)',
          borderWidth: 2,
          fill: true,
          tension: 0.4,
          pointRadius: 0,
          pointHoverRadius: 5
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      aspectRatio: 2.5,
      animation: {
        duration: 750
      },
      interaction: {
        intersect: false,
        mode: 'index'
      },
      plugins: {
        legend: {
          display: true,
          labels: {
            color: '#e4e6eb',
            font: {
              size: 12
            }
          }
        },
        tooltip: {
          backgroundColor: 'rgba(26, 30, 35, 0.95)',
          titleColor: '#e4e6eb',
          bodyColor: '#e4e6eb',
          borderColor: '#2d3139',
          borderWidth: 1,
          padding: 12,
          callbacks: {
            label: function(context) {
              return '$' + context.parsed.y.toFixed(2);
            }
          }
        }
      },
      scales: {
        x: {
          grid: {
            color: 'rgba(45, 49, 57, 0.5)',
            drawBorder: false
          },
          ticks: {
            color: '#9ca3af',
            maxRotation: 0,
            autoSkipPadding: 20
          }
        },
        y: {
          grid: {
            color: 'rgba(45, 49, 57, 0.5)',
            drawBorder: false
          },
          ticks: {
            color: '#9ca3af',
            callback: function(value) {
              return '$' + value.toFixed(2);
            }
          }
        }
      }
    }
  });
}

function startLiveUpdates() {
  // Update every 10 seconds
  updateInterval = setInterval(async () => {
    try {
      const response = await tradingAPI.getLivePrice(props.ticker);
      if (response.data && chart) {
        // Add new data point
        const newLabel = new Date().toLocaleTimeString('en-US', { 
          hour: '2-digit', 
          minute: '2-digit' 
        });
        const newPrice = response.data.current_price;

        // Keep only last 50 data points
        if (chart.data.labels.length > 50) {
          chart.data.labels.shift();
          chart.data.datasets[0].data.shift();
        }

        chart.data.labels.push(newLabel);
        chart.data.datasets[0].data.push(newPrice);
        chart.update('none'); // Update without animation for smooth real-time feel
      }
    } catch (err) {
      console.error('Failed to update live price:', err);
    }
  }, 10000);
}
</script>
