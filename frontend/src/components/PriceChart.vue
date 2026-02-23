<template>
  <div class="w-full">
    <canvas ref="chartCanvas"></canvas>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue';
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
  data: {
    type: Array,
    required: true
  },
  strategy: {
    type: String,
    required: true
  }
});

const chartCanvas = ref(null);
let chart = null;

onMounted(() => {
  createChart();
});

watch(() => props.data, () => {
  if (chart) {
    updateChart();
  }
}, { deep: true });

function createChart() {
  if (!chartCanvas.value) return;

  const ctx = chartCanvas.value.getContext('2d');
  
  const labels = props.data.map(d => 
    new Date(d.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
  );

  const prices = props.data.map(d => d.close);
  
  // Buy and sell points
  const buyPoints = props.data.map((d, i) => d.signal === 1 ? d.close : null);
  const sellPoints = props.data.map((d, i) => d.signal === -1 ? d.close : null);

  const datasets = [
    {
      label: 'Price',
      data: prices,
      borderColor: '#e4e6eb',
      backgroundColor: 'rgba(228, 230, 235, 0.1)',
      borderWidth: 2,
      pointRadius: 0,
      tension: 0.1
    },
    {
      label: 'Buy Signal',
      data: buyPoints,
      borderColor: '#00c853',
      backgroundColor: '#00c853',
      pointRadius: 6,
      pointHoverRadius: 8,
      showLine: false,
      pointStyle: 'triangle'
    },
    {
      label: 'Sell Signal',
      data: sellPoints,
      borderColor: '#ff1744',
      backgroundColor: '#ff1744',
      pointRadius: 6,
      pointHoverRadius: 8,
      showLine: false,
      pointStyle: 'triangle',
      rotation: 180
    }
  ];

  // Add strategy-specific indicators
  if (props.strategy === 'rsi') {
    // Add RSI on secondary axis - we'll simplify and just show it as overlay
    const rsiData = props.data.map(d => d.rsi);
    // Skip RSI visualization for now to keep it simple
  } else if (props.strategy === 'bollinger_bands') {
    const upperBand = props.data.map(d => d.bb_upper);
    const lowerBand = props.data.map(d => d.bb_lower);
    const middleBand = props.data.map(d => d.bb_middle);

    datasets.push(
      {
        label: 'Upper Band',
        data: upperBand,
        borderColor: 'rgba(156, 163, 175, 0.5)',
        borderWidth: 1,
        borderDash: [5, 5],
        pointRadius: 0,
        tension: 0.1
      },
      {
        label: 'Middle Band',
        data: middleBand,
        borderColor: 'rgba(156, 163, 175, 0.3)',
        borderWidth: 1,
        borderDash: [3, 3],
        pointRadius: 0,
        tension: 0.1
      },
      {
        label: 'Lower Band',
        data: lowerBand,
        borderColor: 'rgba(156, 163, 175, 0.5)',
        borderWidth: 1,
        borderDash: [5, 5],
        pointRadius: 0,
        tension: 0.1
      }
    );
  } else if (props.strategy === 'mean_reversion') {
    const ma = props.data.map(d => d.ma);
    datasets.push({
      label: 'Moving Average',
      data: ma,
      borderColor: '#ff9800',
      borderWidth: 2,
      pointRadius: 0,
      tension: 0.1
    });
  }

  chart = new Chart(ctx, {
    type: 'line',
    data: {
      labels: labels,
      datasets: datasets
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      aspectRatio: 2.5,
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
            },
            usePointStyle: true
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
              let label = context.dataset.label || '';
              if (label) {
                label += ': ';
              }
              if (context.parsed.y !== null) {
                label += '$' + context.parsed.y.toFixed(2);
              }
              return label;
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

function updateChart() {
  if (!chart) return;

  const labels = props.data.map(d => 
    new Date(d.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
  );

  chart.data.labels = labels;
  chart.data.datasets[0].data = props.data.map(d => d.close);
  chart.data.datasets[1].data = props.data.map(d => d.signal === 1 ? d.close : null);
  chart.data.datasets[2].data = props.data.map(d => d.signal === -1 ? d.close : null);

  chart.update();
}
</script>
